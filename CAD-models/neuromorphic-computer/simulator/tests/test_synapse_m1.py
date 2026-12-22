"""Comprehensive verification suite for SYNAPSE-M1 / NC-1000 simulator."""

from __future__ import annotations

import unittest

from simulator import (
    AERPacket,
    CoreConfig,
    LearningConfig,
    MeshNoC,
    NC1000Chip,
    NeuroCore,
    VirtualChannel,
)
from simulator.benchmark import (
    run_multicore_mesh_benchmark,
    run_rstdp_robotics_reflex,
    run_stdp_pattern_benchmark,
)


class TestAERNoC(unittest.TestCase):
    def test_packet_bit_exact_roundtrip(self) -> None:
        pkt = AERPacket(
            dst_x=13,
            dst_y=6,
            axon_id=5432,
            payload=177,
            vc_type=VirtualChannel.MODULATOR,
            mcast=True,
            epoch_bit=1,
        )
        word = pkt.pack()
        self.assertTrue(0 <= word <= 0xFFFFFFFF)
        unpacked = AERPacket.unpack(word)
        self.assertEqual(unpacked, pkt)

    def test_xy_dimension_order_routing(self) -> None:
        noc = MeshNoC(width=16, height=8)
        pkt = AERPacket(dst_x=5, dst_y=3, axon_id=12, payload=1)
        path = noc.route_packet((2, 1), pkt)
        # Must move along X first: (2,1)->(3,1)->(4,1)->(5,1), then Y: (5,2)->(5,3)
        self.assertEqual(path, [(2, 1), (3, 1), (4, 1), (5, 1), (5, 2), (5, 3)])
        self.assertEqual(noc.stats.total_hops, 5)
        self.assertEqual(noc.stats.packets_routed, 1)


class TestNeuroCoreDynamics(unittest.TestCase):
    def test_cuba_lif_integration_reset_and_refractory(self) -> None:
        core = NeuroCore(
            0,
            0,
            CoreConfig(
                num_neurons=1,
                alpha_i=0,  # impulse current
                alpha_v=256,  # non-leaky integrator for exact arithmetic test
                v_thresh=200,
                reset_by_subtraction=True,
                refractory_ticks=2,
            ),
        )
        core.add_synapse(pre_axon=0, post_neuron=0, weight=120, delay=0)

        # Tick 0: V = 120 (< 200), no spike
        core.enqueue_spike(0, 1)
        self.assertEqual(core.step(), [])
        self.assertEqual(core.v_mem[0], 120)

        # Tick 1: V = 240 >= 200 -> spike! Reset-by-subtraction leaves V = 40, refrac = 2
        core.enqueue_spike(0, 1)
        self.assertEqual(core.step(), [(0, 1)])
        self.assertEqual(core.v_mem[0], 40)
        self.assertEqual(core.refrac[0], 2)

        # Tick 2 & 3: Refractory holds V=v_reset (0) despite input
        core.enqueue_spike(0, 1)
        self.assertEqual(core.step(), [])
        self.assertEqual(core.v_mem[0], 0)
        self.assertEqual(core.refrac[0], 1)

        core.enqueue_spike(0, 1)
        self.assertEqual(core.step(), [])
        self.assertEqual(core.refrac[0], 0)

    def test_graded_spikes_and_axonal_delay(self) -> None:
        core = NeuroCore(
            0,
            0,
            CoreConfig(
                num_neurons=1,
                alpha_i=0,
                alpha_v=256,
                v_thresh=100,
                graded_spikes=True,
                refractory_ticks=0,
            ),
        )
        core.add_synapse(pre_axon=0, post_neuron=0, weight=80, delay=3)

        # Enqueue payload=2 (total current 160) at t=0 -> should arrive at t=3
        core.enqueue_spike(0, payload=2)
        for tick in range(3):
            self.assertEqual(core.step(), [], f"Unexpected spike at tick {tick}")
        emitted = core.step()  # tick 3
        self.assertEqual(len(emitted), 1)
        nid, payload = emitted[0]
        self.assertEqual(nid, 0)
        # Excess = 160 - 100 = 60 -> 1 + (60 >> 4) = 1 + 3 = 4
        self.assertEqual(payload, 4)

    def test_adaptive_threshold_increases_on_spike(self) -> None:
        core = NeuroCore(
            0,
            0,
            CoreConfig(
                num_neurons=1,
                alpha_i=0,
                alpha_v=256,
                v_thresh=100,
                adapt_enabled=True,
                alpha_a=256,
                adapt_increment=50,
                refractory_ticks=0,
                reset_by_subtraction=False,
            ),
        )
        core.add_synapse(0, 0, weight=120)
        core.enqueue_spike(0, 1)
        self.assertEqual(core.step(), [(0, 1)])
        self.assertEqual(core.adapt[0], 50)
        # Next spike of 120 should NOT cross adapted threshold (100 + 50 = 150)
        core.enqueue_spike(0, 1)
        self.assertEqual(core.step(), [])


class TestPlasticityAndChip(unittest.TestCase):
    def test_stdp_ltp_and_ltd_polarity(self) -> None:
        lcfg = LearningConfig(
            enabled=True,
            three_factor=False,
            trace_decay_pre=240,
            trace_decay_post=240,
            a_plus=64,
            a_minus=64,
            lr_shift=2,
            stochastic_rounding=False,
        )
        # Case 1: Pre before Post -> LTP (weight increases)
        c_ltp = NeuroCore(0, 0, CoreConfig(num_neurons=1, alpha_i=0, alpha_v=256, v_thresh=100, learning=lcfg))
        syn_ltp = c_ltp.add_synapse(0, 0, weight=60)
        c_ltp.add_synapse(1, 0, weight=120, plastic=False)  # strong driver to force post spike
        c_ltp.enqueue_spike(0, 1)  # pre spikes at t=0
        c_ltp.step()
        c_ltp.enqueue_spike(1, 1)  # post spikes at t=1
        c_ltp.step()
        self.assertGreater(syn_ltp.weight, 60)

        # Case 2: Post before Pre -> LTD (weight decreases)
        c_ltd = NeuroCore(0, 0, CoreConfig(num_neurons=1, alpha_i=0, alpha_v=256, v_thresh=100, learning=lcfg))
        syn_ltd = c_ltd.add_synapse(0, 0, weight=60)
        c_ltd.add_synapse(1, 0, weight=120, plastic=False)
        c_ltd.enqueue_spike(1, 1)  # post spikes at t=0
        c_ltd.step()
        c_ltd.enqueue_spike(0, 1)  # pre spikes at t=1
        c_ltd.step()
        self.assertLess(syn_ltd.weight, 60)

    def test_multicore_chip_epoch_propagation_and_benchmarks(self) -> None:
        chip = NC1000Chip(dt_ms=1.0)
        c0 = chip.allocate_core(0, 0, CoreConfig(num_neurons=2, alpha_i=0, v_thresh=100))
        c1 = chip.allocate_core(3, 2, CoreConfig(num_neurons=2, alpha_i=0, v_thresh=100))
        c0.add_synapse(0, 0, weight=120)
        c0.add_route(0, 3, 2, 1)
        c1.add_synapse(1, 1, weight=120)

        chip.inject_external_spike(0, 0, axon_id=0, payload=1)
        s0 = chip.step()
        self.assertEqual(s0, [(0, 0, 0, 1)])
        s1 = chip.step()
        self.assertEqual(s1, [(3, 2, 1, 1)])
        rep = chip.report()
        self.assertEqual(rep.total_spikes, 2)
        self.assertEqual(rep.noc_total_hops, 5)  # (0,0) -> (3,2) = 3 + 2 = 5 hops

    def test_benchmarks_converge(self) -> None:
        stdp = run_stdp_pattern_benchmark()
        self.assertGreater(stdp["weight_separation"], 15.0)

        rstdp = run_rstdp_robotics_reflex()
        self.assertGreater(
            rstdp["w_left_to_steer_right (correct)"],
            rstdp["w_left_to_steer_left (wrong)"],
        )
        self.assertGreater(
            rstdp["w_right_to_steer_left (correct)"],
            rstdp["w_right_to_steer_right (wrong)"],
        )

        mesh = run_multicore_mesh_benchmark()
        self.assertEqual(mesh["allocated_cores"], 16)
        self.assertGreater(mesh["total_synops"], 1000)
        self.assertGreater(mesh["noc_packets"], 100)


if __name__ == "__main__":
    unittest.main()
