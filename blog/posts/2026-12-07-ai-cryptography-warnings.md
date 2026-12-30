---
title: AI found weaknesses in the cryptography behind the internet: what OpenAI, Anthropic and the cloud providers are saying
date: 2026-12-07
type: article
product:
topics: ai, tech
summary: In one week, the NSA warned about AI-found weaknesses in today's encryption, nine tech companies backed a faster move to post-quantum cryptography, Chrome set a date to distrust P-256 certificate authorities, and OpenAI and Anthropic confirmed their unreleased models found the flaws. Here's what was actually said, what's affected, and what to do about it.
sources:
  - Anthropic and OpenAI: Joint statement on cryptography (Dec 5, 2026) | https://www.anthropic.com/news/joint-statement-cryptography
  - Joint industry statement on post-quantum cryptography (Dec 2, 2026) | https://www.anthropic.com/news/joint-statement-post-quantum-cryptography
  - CISA: Joint statement on recent advances in cryptographic and cybersecurity capabilities | https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities
  - Cryptography Incident Review Group: Statement 1 (Nov 30, 2026) | https://cirg.org/statements/1/
  - Google: Keeping HTTPS connections safe in Chrome | https://blog.google/security/keeping-https-connections-safe-in-chrome/
  - Cloudflare: Project Quantum Leap | https://blog.cloudflare.com/project-quantum-leap
  - Let's Encrypt: Cryptographic algorithms (Dec 3, 2026) | https://letsencrypt.org/2026/12/03/crypto-algorithms
  - AWS Security Blog: AWS post-quantum cryptography migration plan | https://aws.amazon.com/blogs/security/aws-post-quantum-cryptography-migration-plan/
  - Cloudflare: Post-quantum support in browsers and libraries | https://developers.cloudflare.com/ssl/post-quantum-cryptography/pqc-support/
  - OpenSSL 3.5 release notes | https://openssl-library.org/news/openssl-3.5-notes
  - OpenSSH: Post-quantum cryptography | https://www.openssh.org/pq.html
  - Signal: Signal Protocol and post-quantum ratchets | https://signal.org/blog/spqr/
  - Apple Security: iMessage with PQ3 | https://security.apple.com/blog/imessage-pq3/
  - CSO Online: NSA urges immediate post-quantum shift after AI labs report cryptography breakthroughs | https://www.csoonline.com/article/4256210/nsa-urges-immediate-post-quantum-shift-after-ai-labs-report-cryptography-breakthroughs.html
  - TechCrunch: OpenAI and Anthropic say newfound cryptography vulnerabilities aren't an immediate threat | https://techcrunch.com/2026/12/05/openai-and-anthropic-say-newfound-cryptography-vulnerabilities-arent-an-immediate-threat/
  - The Next Web: OpenAI and Anthropic confirm their AI found the flaws behind NSA warning | https://thenextweb.com/news/openai-anthropic-cryptography-weaknesses-joint-statement
---
For years the reason to move to post-quantum cryptography was a future one: one day a large quantum computer would break RSA and elliptic curves, so start migrating now. This week a second reason showed up, and it isn't a quantum computer. It's AI.

On December 2 the NSA told the owners of national security systems to move to post-quantum cryptography immediately, citing discoveries that frontier AI companies had disclosed to the government. On December 5, OpenAI and Anthropic confirmed in a joint statement that researchers at both companies, testing models that haven't been released, separately found weaknesses in some of the cryptography that protects the internet. In between, nine of the largest tech companies, including all three big hyperscalers, backed a faster migration, and Google set a date for Chrome to stop trusting a whole class of certificate authority keys.

Nobody has published the details, and that's deliberate. Here's what's actually been said, what it does and doesn't affect, and what to do now.

{{diagram:ai-crypto-timeline}}

## What OpenAI and Anthropic said

The joint statement is short and careful. The two labs say their researchers found the weaknesses independently while testing unreleased models, that the weaknesses sit in the underlying mathematics and have always been there, and that they reported them to the US government and are coordinating disclosure with it. Three points matter most:

- **Not the new standards:** the findings don't affect NIST's post-quantum standards, ML-KEM for key exchange and ML-DSA for signatures.
- **Not an immediate threat:** the labs say the public isn't at immediate risk, which matches the government's own wording.
- **No details:** they aren't publishing their methods, the exact timing of the discoveries, or which algorithms are affected.

Both companies also say they're moving their own systems to post-quantum cryptography in the first half of 2027, with critical systems first.

It helps to separate this from something else Anthropic did the same week. On November 30 it published four research papers on lattice cryptography, the math behind ML-KEM and ML-DSA. An independent panel of cryptographers, the Cryptography Incident Review Group (CIRG), had seen that work since November 16. Its assessment: the papers describe a quantum attack on certain structured lattice problems, but against the NIST standards it needs far more computation than the best earlier attacks, which were already out of reach. CIRG calls the cost "galactic". The joint statement says the newly disclosed weaknesses are unrelated to those papers. So there are two stories: a theoretical result that doesn't threaten the post-quantum standards, and an undisclosed finding about the cryptography we use today.

## What the government said

The NSA's advisory tells national security system owners, operators and vendors to speed up their move to post-quantum cryptography now, to write the CNSA 2.0 algorithms into what they buy, and to check that their vendors are ready. It names no company and no algorithm. In a joint statement the same day, the NSA, CISA and the Office of the National Cyber Director said the advances don't present an immediate and widespread threat, while still asking industry and government to upgrade quickly.

The most telling detail is in the NSA's companion guidance on where to start. During an inventory, it says to flag elliptic curves other than P-384 and P-521 for ECDH and ECDSA, along with EdDSA. Cryptographer Filippo Valsorda has read that as pointing at P-256, X25519 and Ed25519, which between them carry most of today's TLS and SSH traffic. The NSA hasn't confirmed that reading. Across the Atlantic, the UK's National Cyber Security Centre told the Financial Times the discovery is new and valid.

## What the hyperscalers and the browsers did

On December 2, Amazon, Anthropic, Apple, Cloudflare, Google, Meta, Microsoft, OpenAI and Oracle signed a short joint statement backing the government's guidance and promising to speed up the move to NIST's post-quantum standards. It has no dates of its own, but several of the signers acted within days:

- **Google Chrome:** from March 15, 2027, Chrome intends to stop trusting certificate authority keys that use ECDSA P-256. A site whose certificate chains to such a CA will show a full-page warning. Google asks site operators to check every certificate in their chain, get a replacement before that date, move their own server keys off P-256, and turn on hybrid key exchange, X25519MLKEM768. Chrome also plans to support Merkle Tree Certificates for post-quantum authentication early next year.
- **Cloudflare:** it moved its goal of being fully post-quantum from 2029 to the end of 2027, with post-quantum certificates in the first quarter and post-quantum TLS, SSH and tokens on its interfaces by the second. Its CEO, Matthew Prince, went further than any official statement and advised people to assume anything using RSA or elliptic curve cryptography is affected.
- **Let's Encrypt:** it's working on ML-DSA Merkle Tree Certificates and aiming for early February 2027, though it says that date isn't firm. Its CA hierarchy already uses ECDSA P-384 and RSA, not P-256.
- **AWS:** in a December 2 update to its migration plan, AWS said Anthropic's lattice paper doesn't give a practical way to break the NIST algorithms and its strategy hasn't changed. AWS-LC, the cryptography library under s2n-tls, already supports ML-KEM.

The reaction wasn't all alarm. Bitcoin and other cryptocurrencies sold off on the news, and sociologist Zeynep Tufekci called the response overblown, while still asking for accountability and standards. Both reactions fit the facts as they stand: a real finding, no public details, and an official line that says don't panic, but move.

## Why this changes the timeline

The old argument for post-quantum migration was "harvest now, decrypt later": someone records your encrypted traffic today and decrypts it when a quantum computer arrives, maybe in ten years. That gave most organizations a comfortable runway.

This week says the threat to classical public-key cryptography may come from better math, found faster by AI, rather than only from quantum hardware. You can't predict when better math arrives. That's why Cloudflare cut two years, why the labs set mid-2027 for themselves, and why Chrome gave P-256 certificate authorities just over three months.

{{diagram:ai-crypto-affected}}

## What to do now

None of this needs panic. Every official statement says there's no immediate, widespread threat. But the warning came from the people who found the problem, the government they told, and the companies that run most of the internet, all in the same week. The useful response is to do the groundwork now, so that when the details or the fixes arrive, all that's left is to deploy them.

**If you run IT or security for an organization:**

1. **Take an inventory of your cryptography.** List every certificate chain, TLS endpoint, SSH key, VPN, code-signing key and HSM, and record the key type and size of each, including every CA above a server certificate. This is the NSA's first step too. For any HTTPS endpoint, this shows the whole chain:

```bash
host=www.example.com
openssl s_client -connect $host:443 -showcerts </dev/null 2>/dev/null \
  | awk '/BEGIN CERT/{n++} n{print > ("cert" n ".pem")}'
for f in cert*.pem; do
  openssl x509 -in "$f" -noout -subject -text \
    | grep -E "^subject=|Public Key Algorithm|Public-Key:|NIST CURVE"
done
```

An RSA certificate shows `rsaEncryption` and a key size. A CA certificate that shows `NIST CURVE: P-256` is the kind Chrome's change is about.

2. **Replace public P-256 chains before March 15, 2027.** If any CA in a public site's chain uses a P-256 key, get a new certificate from your CA before Chrome's deadline. Google's announcement talks about public certificate authorities and doesn't say how it treats enterprise roots, so check your internal CA as well.

3. **Turn on hybrid post-quantum key exchange.** X25519MLKEM768 pairs today's X25519 with ML-KEM, so a connection stays safe as long as either one holds. It's already on by default in OpenSSL 3.5 and Go 1.24, and OpenSSH 10.0 made its post-quantum equivalent, mlkem768x25519-sha256, the default for SSH. Often the work is just upgrading the server, load balancer or CDN in front of your services.

4. **Choose stronger classical keys for anything new.** Until post-quantum certificates arrive next year, use P-384 or RSA 3072 rather than P-256 for new keys. That lines up with the curves the NSA didn't flag and with Let's Encrypt's new recommended defaults.

5. **Protect long-lived secrets first.** Traffic recorded today can be decrypted later, so anything that must stay private for years, such as health, legal, financial or government data, should be the first to move to post-quantum key exchange.

6. **Ask your vendors.** Find out when your backup software, storage, network gear, key managers and HSMs will support ML-KEM and ML-DSA. Firmware signing and hardware roots of trust are the hardest to change, and the NSA singles them out.

**If you're an ordinary user:**

- **Keep your browser, phone and apps updated.** Chrome and Edge 131 and later, Firefox 132 and later, Safari 26 and Apple's 26 operating systems already use hybrid post-quantum key exchange by default, and updates are how the next fixes will reach you.
- **Your messages are already ahead.** Signal and iMessage both added post-quantum protection to their encryption before this week's news.
- **Don't fall for scams.** Big security news brings phishing that uses it, such as fake "urgent encryption update" emails. Real updates come through your app store and your software's own update settings.
