---
title: VCF Operations Content Builder drafts management packs for third-party gear
date: 2026-12-03
type: update
product: vcf
topics: vmware, ai
sources:
  - VCF Blog: Build Custom Management Packs Without Writing Code in VCF Operations | https://blogs.vmware.com/cloud-foundation/2026/12/03/vcf-operations-content-builder/
---
A management pack is what teaches VCF Operations how to monitor something it does not natively understand, such as a server's out-of-band controller. Writing one has meant reading the vendor's API documentation and scripting the collection by hand, which is why a lot of third-party hardware ends up unmonitored. Content Builder is a new VCF Operations workflow that tries to remove most of that work.

You point it at a live API endpoint. The walkthrough uses an HPE iLO server: you enter the endpoint URL, assign a collector, supply credentials and trust the connection. It works with HTTP, POST and SOAP endpoints, and it can create a new management pack design or edit an existing one. You then describe what you want collected, for example chassis telemetry, and an embedded AI assistant queries the endpoint, reads the payload and offers the metrics and properties to select. It also proposes object relationships, such as a chassis linked to its power supplies, fans, network adapters and temperature sensors.

Two details matter for governance. The models are reached through VCF Private AI Services, not by connecting directly to an outside model provider, so model control stays in the Agentic Control Center. And nothing is applied automatically: each generated API mapping carries an AI confidence rating, and you review the mappings and relationships and approve the design before it is committed.

Before you commit the pack, you run a live connection test to preview the payload, inspect object details and check the collection logs. Once the data looks right, you install the pack into your repository and attach the cloud account credentials to begin polling. Pre-configured dashboards become available for the new objects once onboarding finishes, and a finished pack can be exported from the Solutions Catalog so other teams can monitor identical hardware without repeating the setup. Onboarding is quoted as dropping from days to minutes. I'd treat that as a vendor figure until you have timed it on your own equipment.

If you have hardware sitting outside monitoring because nobody had time to write an integration, start with one device that has a live API endpoint. Review the relationship mappings closely, since the dashboards use the relationship hierarchy established during setup.
