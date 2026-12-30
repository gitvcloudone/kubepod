---
title: Memory tiering in VCF 9.1: Deep Dive
date: 2026-12-07
type: article
product: vcf
topics: vmware
summary: Memory is what decides the host count in most VMware designs, and DRAM is the most expensive part of a server. Memory tiering in VCF 9 puts cold memory pages on a local NVMe drive so a host can offer up to twice its DRAM at the default ratio. Here's how it works, what changed in 9.1, where it fits, what it really saves, and the hard limits on drives, sizes and workloads.
sources:
  - Broadcom: What's New with Memory Tiering in VCF 9.1 (Dave Morera, May 2026) | https://brcm.tech/vcf-memory-tiering
  - Broadcom VCF blog: Why VMware memory tiering is not just swapping to NVMe (Oct 30, 2026) | https://blogs.vmware.com/cloud-foundation/2026/10/30/why-vmware-memory-tiering-is-not-just-swapping-to-nvme/
  - Broadcom VCF blog: VMware advanced memory tiering, tips for success | https://blogs.vmware.com/cloud-foundation/2026/04/07/vmware-advanced-memory-tiering-tips-for-success/
  - Broadcom KB 449016: NVMe memory tiering activation thresholds and monitoring in vSphere 9.x | https://knowledge.broadcom.com/external/article/449016/understanding-nvme-memory-tiering-activa.html
  - vdan.cz: NVMe memory tiering in vSphere 8.0 U3, ESX 9.0 and 9.1 | https://vdan.cz/vmware/esxi/unlocking-memory-efficiency-with-nvme-memory-tiering-in-vsphere-9-0/
  - ProVirtualzone: VCF 9.1 memory tiering, before you cut the DRAM | https://www.provirtualzone.com/vcf-9-1-memory-tiering-before-you-cut-the-dram/
  - Broadcom VCF blog: Advanced memory tiering enhancements in VCF 9.1 | https://blogs.vmware.com/cloud-foundation/2026/05/07/advanced-memory-tiering-enhancements-in-vmware-cloud-foundation-9.1/
  - Broadcom Community: Problem with memory tiering and client VMs | https://community.broadcom.com/vmware-cloud-foundation/discussion/problem-with-memory-tiering-and-client-vms
  - Broadcom KB 2097593: Transparent Page Sharing management and default settings | https://knowledge.broadcom.com/external/article?legacyId=2097593
  - Broadcom TechDocs: ESX 9.1.2.0 release notes | https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/release-notes/vmware-cloud-foundation-9-1-2-0-release-notes/esx-9-1-2-0-release-notes.html
  - TrendForce: 4Q26 memory contract price forecast (Sep 30, 2026) | https://www.trendforce.com/presscenter/news/20260930-13258.html
  - The Register: DRAM prices expected to double in Q1 (Feb 2, 2026) | https://www.theregister.com/2026/02/02/dram_prices_expected_to_double/
  - Synopsys: More cores, same wall, why the CPU comeback runs through the DIMM | https://www.synopsys.com/blogs/chip-design/cpu-comeback-runs-through-dimm.html
  - arXiv: TPP, Transparent Page Placement for CXL-enabled tiered memory | https://arxiv.org/abs/2206.02878v2
---
Size almost any VMware cluster and the same thing happens: memory runs out first. The CPUs sit at 40 or 50 percent, the memory bar is full, and the only way to add VMs is to add hosts. Each of those hosts brings more cores to license and more DRAM, which is now the most expensive part of a server.

{{diagram:memtier-memory-bound}}

## Why clusters run out of memory first

This isn't a VMware quirk. It's where the whole industry has ended up, for three reasons.

**Apps keep asking for more memory.** Every layer of a modern stack holds more in RAM than it used to: the guest OS, the Java, .NET or Node runtime and its heap, the cache in front of the database, the search index, the analytics engine that works in memory. AI adds another layer, with embeddings, vector databases and models served from CPU memory that all want their data resident. And most VMs are sized for their busiest day and never resized, so allocated memory grows faster than the memory actually in use.

**CPUs grew faster than memory.** Server core counts have climbed steeply; ESX 9.1.2 supports AMD's EPYC 9006 at up to 256 cores per socket. Memory per core hasn't kept pace, and chip designers now talk about a "memory wall," where cores sit waiting on memory rather than compute. When a refresh moves to higher-core CPUs, the CPU demand fits on fewer hosts, but the memory demand doesn't shrink. The new hosts hit their memory limit sooner than the old ones did.

**DRAM got expensive.** AI servers are absorbing memory supply. TrendForce reported conventional DRAM contract prices rising 90 to 95% in a single quarter in early 2026, and still forecasts another 10 to 15% for the fourth quarter, with server DRAM undersupplied. Filling every DIMM slot used to be the easy answer to a memory-bound cluster. Now it's the expensive one.

That's why the same idea is showing up everywhere. Linux added support for moving cold pages to a slower memory tier, building on Meta's TPP work merged in Linux 5.18, and CXL memory expanders add a cheaper, slower tier of RAM to a server. VMware's memory tiering is the same idea at the hypervisor, using an NVMe drive as the slower tier.

Memory tiering is VMware's answer. It shipped as a tech preview in vSphere 8.0 Update 3, became generally available in VCF 9.0, and got a meaningful update in VCF 9.1. The idea is simple: most of the memory a VM is given isn't being used at any moment, so keep the busy part in DRAM and put the idle part on a fast local NVMe drive. At the default setting a host offers twice its DRAM.

It's not the old memory overcommit trick, and it's not swap. Here's how it works, what it's good for, what it actually saves, and the boundaries you need to design around.

## What memory tiering is

Memory tiering turns a host's memory into two tiers. Tier 0 is DRAM. Tier 1 is a dedicated NVMe drive. The VM sees one block of memory and needs no changes inside the guest: no driver, no agent, no reboot of the guest OS. ESX decides which tier each page lives in.

The default ratio is 1:1, so a host with 1 TB of DRAM and a 1 TB tier offers 2 TB of memory to VMs. You can set the tier from 1% to 400% of DRAM, but Broadcom recommends staying at 1:1 unless you have good data on how much of your memory is actually active.

Broadcom's headline claims for the feature are up to 40% lower total cost, twice the VM consolidation, and 20 to 30% better CPU efficiency. The last one sounds odd until you remember why clusters are memory bound in the first place: the CPUs are already there and paid for, they're just waiting for memory. Give them more memory and the same cores run more VMs.

## How it works

{{diagram:memtier-how}}

ESX scans VM memory in the background and scores each page on two things: how recently it was touched and how often. Broadcom's slides group pages as hot, warm, cold and very cold. Hot and warm pages stay in DRAM. Cold and very cold pages move to the NVMe tier. When a VM touches a page on NVMe again, it comes back to DRAM.

Three details matter for understanding the behavior:

- **It starts before there's a problem.** Pages don't move while the host has plenty of DRAM. They start moving at about 80% DRAM use, well before the host would start ballooning or swapping. More on that below.
- **Only VM memory is tiered.** ESX itself always runs in DRAM. Swap, by contrast, can reach any page, including kernel memory under extreme pressure.
- **It's selective, swap isn't.** Swap picks pages with no regard for activity, so busy pages get pushed to disk along with idle ones. Tiering only moves pages it has already classed as cold. Broadcom puts the overhead at roughly an eighth of a CPU core on smaller hosts.

Broadcom's own example shows why this works. A VM is given 512 GB and actively uses about 200 GB. On a tiered host, the 312 GB of cold pages move to NVMe and the database keeps running at DRAM speed on the part it actually uses.

## When pages actually move

ESX classifies pages all the time, but it only moves them when it needs the room. Broadcom's KB puts the trigger at approximately 80% of DRAM consumed. At 70 to 75%, nothing moves. The exact point is worked out per host from the VMkernel's minFree, the free memory buffer it keeps and scales with host memory size, so it lands near 80% rather than exactly on it.

The trigger counts **consumed** DRAM, not active memory. That distinction matters. When a guest touches a page, even once, ESX has to back it with real DRAM, and that page counts toward the 80% until it's moved. Once the host crosses the line, the coldest pages go first, and DRAM use settles around the threshold with the working set in DRAM and the rest on NVMe.

Two things follow from this. A lightly loaded tiered host shows an empty NVMe tier, which is normal: it simply hasn't needed it. And the savings only show up when you actually load hosts past the trigger, which is the whole point of sizing with tiering.

## What changed in VCF 9.1

VCF 9.0 proved the idea. VCF 9.1 makes it easier to run:

- **Software mirroring of the NVMe tier.** In 9.0, protecting the tier meant hardware RAID 1: a RAID controller, a Tri-Mode controller or Intel VROC. In 9.1, ESX can mirror the tier across two NVMe drives itself, with no RAID controller.
- **Simpler setup.** Tiering is configured in one place through vSphere configuration profiles, the partitions are created automatically, and enabling it needs maintenance mode but no reboot. Broadcom says configuration takes less than half the time it did.
- **A new command namespace.** `esxcli memtier` replaces the 9.0 commands spread across `esxcli system tierdevice` and kernel settings.
- **VMs that can't be tiered still power on.** In 9.0, some VM types, such as Fault Tolerance, confidential computing and very large VMs, couldn't power on at all on a tiered host. In 9.1 they power on and simply stay in DRAM. Nested VMs can now use tiering too, which matters for Windows, as covered below.
- **Better observability.** vCenter shows the configuration state, consumed memory per tier and tier device health at host and cluster level. VCF Operations adds a what-if analysis that estimates the savings of turning tiering on for a cluster.
- **Faster.** Broadcom measured 16% more HammerDB MySQL throughput than the same test on 9.0, and 12% less CPU.

## Where it fits, and where it doesn't

Tiering pays off when a lot of the memory you've allocated is idle, which describes most general-purpose estates. Broadcom says most workloads have 10 to 30% of their memory active at any moment. Good candidates:

- General server virtualization: web, app, file and infrastructure servers
- VDI, where many desktops sit idle for long stretches
- Dev and test environments
- Databases with moderate memory activity
- Memory-bound clusters where CPU utilization is low

Poor candidates are workloads that keep most of their memory hot or can't tolerate extra latency: SAP HANA and other in-memory databases, high-performance and latency-sensitive applications, and monster VMs. Some VM types are kept in DRAM automatically, covered in the boundaries below.

## Is your cluster a good fit?

{{diagram:memtier-eligibility}}

Two numbers decide it. The first is **active memory as a share of host DRAM**. Under 50% is Broadcom's recommended range. Between 50 and 75% some active data starts landing on NVMe and you may see an impact. Over 75%, expect performance loss. If you plan a ratio above 1:1, you want active memory even lower than 50%.

The second is **NVMe read latency** on the tier device once it's running: under 200 microseconds is good, 200 to 400 needs watching, and over 400 is likely hurting performance.

Measure active memory over a busy period, at month end or during a batch window, not on a quiet Tuesday. VCF Operations in 9.1 has the what-if analysis built in. On a host that already runs tiering, this shows per-VM figures over SSH:

```bash
memstats -r vmtier-stats -u mb -s name:memSize:active:tier1Target:tier1Consumed
```

In the vSphere Client, the Memory view under Performance > Advanced has read and write bandwidth and latency counters for each memory type.

## Windows guests

Windows deserves its own look, because it touches a lot of memory. It touches most of its memory around boot, zeroes free pages in the background, and fills spare RAM with cached files through SysMain, the service that used to be called SuperFetch. All of that makes Windows VMs look like they use 100% of their memory.

That fills DRAM sooner, but it doesn't defeat tiering. Tiering scores pages on recency and frequency, so a page touched once at boot goes cold and is among the first to move once the host passes the trigger. Cached file pages that nobody reads are good NVMe material too. Pages Windows has zeroed are even easier: ESX still shares identical pages within a VM, so zeroed pages can be reclaimed without going to NVMe at all. Treat that as a bonus, not something to size on.

What does hurt is memory that gets touched **repeatedly**. Full antivirus or Defender scans, backup agents, indexing and scheduled maintenance can sweep large parts of memory on a cycle. If that cycle is shorter than the time tiering needs to call a page cold, pages keep bouncing back to DRAM and the VM's active memory looks much higher than its real workload. So measure active memory on Windows VMs through those windows, not on a quiet day, and don't assume Broadcom's 10 to 30% applies to your Windows estate until you've seen it.

The bigger catch is **virtualization-based security**. Credential Guard and memory integrity, on by default in many Windows 11 and Server 2025 builds, turn on VBS, and a VBS guest is a nested virtualization guest as far as ESX is concerned.

- **VCF 9.0:** VBS with memory tiering is unsupported. Broadcom's Duncan Epping said so on the Broadcom Community forum, in a thread where Windows 11 VMs hung on tiered hosts while Server 2019 and 2022 VMs were fine.
- **VCF 9.1:** nested VMs can use tiering. Broadcom's 9.1 blog says they're fully supported and take part like any other VM, while Broadcom's 9.1 session material says the VM needs `sched.mem.enableNestedTiering = TRUE`. To be safe, set it before power-on. Without it, VBS VMs power on but stay entirely in DRAM.

For VDI on Windows 11, check whether the desktop image runs VBS before counting on any tiering savings. It decides whether the biggest VDI benefit exists at all. Boot storms are the other VDI stress point: many desktops starting at once push DRAM use up quickly, and the NVMe drive has to absorb the moves. That's one reason the drive class below matters.

## The boundaries

{{diagram:memtier-boundaries}}

This is the part that catches people. Tiering puts VM memory on a drive, so the drive, its size and its protection are design decisions, not afterthoughts.

**The drive has to be enterprise grade.** It must be a local NVMe drive listed in the Broadcom Compatibility Guide. Broadcom's guidance is an enterprise mixed-use drive rated for 3 drive writes per day or more, Endurance Class D (at least 7,300 TB written) and Performance Class F (100,000 to 349,999 writes per second) or G (350,000 and up). Memory pages are written constantly, and cheap read-intensive or consumer drives risk early failure, instability and poor performance. NVMe over Fabrics and network-attached drives aren't supported.

**The drive is dedicated to tiering.** It can't be a vSAN cache or capacity device, a VMFS datastore or the boot device, and any existing partitions on it are removed. On a vSAN ESA host that means budgeting a separate drive (or two, for mirroring) rather than borrowing one from the vSAN pool.

**Size it to the ratio, and buy a bit more.** The tier partition can be from 8 GB to 4 TB. ESX uses the smaller of the partition size and DRAM times the ratio, so at 1:1 a host with 1 TB of DRAM uses 1 TB of tier even if the drive is 1.6 TB. Broadcom's advice is to buy at least as much NVMe as DRAM, and a bit more. The 4 TB cap matters on very large hosts: a host with 6 TB of DRAM can't reach 1:1.

**Decide how you'll protect it.** Without redundancy, a failed tier drive takes out the VMs that have pages on it. A VM keeps running until it touches a page on the failed drive and then powers off; vSphere HA restarts it elsewhere. VMs with all their pages in DRAM aren't affected. With a mirror, running VMs carry on. VCF 9.1's software mirroring needs two drives, and the mirror must be at least as large as the primary. Hot-plug isn't supported, so a failed drive is replaced with the host in maintenance mode. vCenter raises an alarm when a tier device isn't healthy.

**Some VMs never use the NVMe tier.** In 9.1 these power on but stay in DRAM:

- VMs with latency sensitivity set to high
- Fault Tolerance VMs
- Confidential VMs using AMD SEV, Intel SGX or Intel TDX
- VMs using 1 GB pages, preallocated or pinned memory
- VMs with PCI passthrough, UPT or vQAT devices
- Large VMs. Broadcom's 9.1 guidance is to turn tiering off for VMs over 512 GB or 64 vCPUs and give them a full memory reservation.

That last point affects sizing. A fully reserved VM takes its DRAM out of the shared pool, which lowers the effective ratio for everything else on the host.

**Some operations change.** Don't run memory overcommit on top of tiering. Quick Boot and suspend to memory aren't supported on tiered hosts. Changing the ratio or replacing a drive needs maintenance mode. vMotion behaves differently enough to need its own section.

## vMotion, DRS and maintenance

A tiered VM still moves like any other, but two things change.

**It takes longer.** Broadcom and field reports put vMotion of a tiered VM at about 1.5 to 2 times the time of an all-DRAM VM, and DRS moves slow down the same way. The source host has to read the VM's cold pages back from NVMe before it can send them, which is slower than copying from DRAM.

**The page history stays behind.** How hot or cold each page is isn't carried to the destination host yet; Broadcom has said that's planned for a future release. The destination starts without any history, has to watch the VM for a while to learn what's cold, and if it's already near the trigger, the arriving VM pushes it over and pages start moving on incomplete information. Expect a short settling period on busy hosts.

What that means in practice:

- **Maintenance takes longer.** Entering maintenance mode, rolling upgrades and firmware updates all evacuate hosts, so plan for 1.5 to 2 times the evacuation time.
- **Keep DRS calm.** Every move throws the VM's page history away. A more conservative DRS migration threshold avoids churn on tiered clusters.
- **Give vMotion bandwidth.** Fast vMotion networks and multiple vMotion interfaces matter more here.
- **Big VMs feel it most.** They take longest to move and longest to settle, another reason Broadcom suggests keeping VMs over 512 GB in DRAM with a full reservation.
- **Keep clusters consistent.** I haven't found Broadcom guidance on moving a tiered VM to a host without tiering, so configure every host in a cluster the same way.

vSphere HA is different. A VM restarted after a host failure boots fresh, so there's nothing to copy, just the normal boot behavior covered above.

## Real-world savings

Broadcom's cost model in its VCF 9.1 session compares two builds of the same two-socket, 96-core server:

- **DRAM only:** 2 TB of DDR5, total about $128,268
- **Tiered:** 1 TB of DDR5 plus one 1.6 TB NVMe drive, total about $74,847

That's about 42% less per host, or up to $5.34M across 100 hosts, using street pricing for 64 GB DDR5 modules. Two things to note before you quote it. It's a net-new or refresh comparison, so the saving comes from DRAM you don't buy. And it uses a single NVMe drive, so add a second if you plan to mirror. Even so, the gap is large, because DRAM is priced per GB at many times the cost of NVMe.

For an existing cluster, the bigger saving is usually hosts, and with VCF's per-core licensing, fewer hosts means fewer cores to license.

{{diagram:memtier-sizing}}

Here's a simple example. A workload has 7.2 TB of VM memory, 30% of it active, and enough CPU demand to fit on four hosts. The hosts have 2 x 48 cores and 1 TB of DRAM.

- **Without tiering,** memory decides. At 90% usable memory per host, 7.2 TB needs eight hosts, plus one spare for HA: nine hosts and 864 cores.
- **With 1:1 tiering,** each host offers 2 TB, so capacity alone would need four hosts. But the active memory rule decides: 2.16 TB of active memory has to stay under 50% of each host's DRAM, which needs five hosts, plus one spare: six hosts and 576 cores.

That's three fewer hosts and 288 fewer cores to license, and the six hosts run at a much healthier CPU utilization. Notice that the 50% rule, not raw capacity, set the answer. If you size tiering on capacity alone, you'll put too much active memory on NVMe.

The same caveats apply to any real design: price the NVMe drives with current quotes (mixed-use NVMe prices have risen too), include them on every host including the HA spare, check the large and excluded VMs, since they don't benefit, and count Windows VMs with VBS as DRAM only until you've tested the 9.1 opt-in on your builds.

## Turning it on in 9.1

The supported path is the vSphere Client: set up tiering in the cluster's configuration profile, pick the drive or drives, set the ratio and let ESX remediate the hosts one at a time. Each host goes into maintenance mode, so you need vMotion-compatible VMs and spare capacity. For a single host, or to check a host's state, the new commands are:

```bash
esxcli memtier device list --available
esxcli memtier enable -d <device>
esxcli memtier config set --tier-size-pct 100
esxcli memtier status get
```

Encryption of the tier can be turned on per host or per VM if your security policy needs memory pages encrypted at rest.

## The bottom line

Memory tiering is the most useful capacity feature VMware has shipped in years, because it goes straight at the thing that decides most host counts. It's not free memory, though. It's a design choice with real boundaries: an enterprise mixed-use NVMe drive dedicated to the job, sized at least to DRAM and ideally mirrored, a cluster whose active memory stays under half of DRAM, and a short list of VMs that will always need DRAM.

Measure active memory first, size on the 50% rule rather than raw capacity, and start with 1:1. For most general-purpose and VDI clusters, the result is fewer hosts, fewer cores to license and CPUs that finally earn their keep.
