---
name: network-interface-health
description: Diagnose physical-layer and queueing symptoms on router, switch, and Linux interfaces — CRC and input errors, runts/giants, input versus output drops, resets and flapping, speed/duplex mismatch, MTU problems — by comparing counter deltas on both ends of a link. Use when an interface shows errors, drops, flapping, or a negotiation mismatch, or users report loss on one segment.
---

# Interface health: deltas, both ends, then conclusions

Interface counters are cumulative history, not current events. A port with a
million CRCs may have been healthy for a year since a bad cable was replaced.
Every diagnosis here rests on three habits: measure the *rate* over a known
interval, look at *both ends* of the link, and separate physical errors from
queueing drops before touching anything.

## Capture a baseline (read-only)

```text
show interfaces <interface>
show interfaces <interface> status
show logging | include <interface>
```

Linux hosts:

```text
ip -s link show <interface>
ethtool <interface>
ethtool -S <interface>
```

Record counters with a timestamp, wait a defined interval (minutes, or long
enough to reproduce the symptom), capture again, and work from the deltas.
Do not clear counters to "start fresh" until the baseline is saved — clearing
destroys evidence and, on shared devices, other people's baselines too.
Clearing is a change; it needs the same authorization as other device actions.

## Read the counters by family

**Physical / framing** — CRC errors (received frame failed checksum: cable,
dirty fiber, failing optic, duplex mismatch), runts (undersized frames:
duplex/collision problems, faulty NIC), giants (oversized: MTU/jumbo boundary
mismatch), resets (hardware/driver/optic/power, often with flaps),
collisions (half-duplex operation where full was expected).

**Queueing** — input drops (device could not accept inbound traffic: bursts,
oversubscription, punt-to-CPU pressure), output drops (egress queue full:
congestion, QoS policy, undersized uplink). Drops with clean physical
counters are a capacity or policy story, not a cabling story.

Aggregate counters ("input errors") only tell you to look at the sub-counters;
never conclude from the aggregate alone.

## Diagnosis paths

### CRCs / input errors incrementing
Receive-side errors describe the signal *arriving* at that port, so the fault
is usually upstream of it: the far-end transmitter, the cable/fiber, or the
optic. Check the far end's output errors and state, then work the physical
layer in cheap-to-expensive order: reseat/replace patch cable, clean or swap
fiber and optics (one variable at a time, re-measuring between swaps), confirm
speed/duplex agree on both sides. Correlate with log timestamps — errors that
only increment during a nightly backup point at load-dependent marginal
optics, not a dead cable.

### Drops
Separate input from output first. For output drops, compare offered rate to
link capacity and inspect queue/QoS counters before tuning anything: if a
1G uplink carries 950 Mbps sustained, drops are arithmetic, and queue tuning
only chooses *which* packets die. For input drops, look for burst sources,
broadcast/multicast storms, and CPU-path punting. Prove congestion before
prescribing for it.

### Speed/duplex
Prefer auto-negotiation on both ends of modern Ethernet. The classic failure
is one side hard-set to full-duplex and the other left on auto: the auto side
falls back to half, producing late collisions and CRCs under load while
looking fine idle. If hard-setting is truly required, set both ends
identically and document why.

### Flapping
Count state changes in the log over a window and look for pattern: periodic
flaps suggest keepalive/timer, power, or a marginal optic negotiating down;
flaps correlated with traffic peaks suggest errors crossing a threshold;
flaps on many ports at once suggest the switch, its power, or its uplink —
not many simultaneous bad cables.

## Scripting the parse

When automating, slice each interface's block from its header to the next
header before extracting counters; fixed-width character windows misassign
counters on long blocks. Keep raw output with the parsed result, and alert on
delta-over-interval, never on absolute counter values.

## Worked example

Users on one floor report loss; the access switch port shows CRCs. Baseline
both the switch port and the host NIC, wait ten minutes of normal use: CRCs
increment on the switch receive side, host transmit clean, duplex full/full.
That points at the path host→switch: swap the patch lead, re-baseline, deltas
stop. Had output drops incremented instead with clean CRCs, the next step
would have been uplink utilization, not cabling.

## Verification gate

A fix is verified when, over an interval that previously produced errors
under comparable load, the relevant deltas stay at zero (or drops are
explained by measured saturation with a capacity decision recorded), both
ends agree on speed/duplex/MTU, and the log shows no new flaps.

## Pitfalls

- Clearing counters before saving a baseline.
- Diagnosing from one end of the link.
- Treating historical counters as an active fault — or a quiet five minutes
  as proof of repair.
- Mixing fixed duplex on one side with auto on the other.
- Replacing hardware for output drops caused by plain congestion.
- Changing routing/firewall config to chase a physical-layer fault.
