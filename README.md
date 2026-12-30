# KubePod

The site at [kubepod.com](https://kubepod.com): articles and updates on AI, cloud and infrastructure, and the Amazon EVS overview
and deployment guide.

- **Blog:** written in `blog/posts/`. See [blog/README.md](blog/README.md). The pages are generated, so don't edit them by hand.
- **Publishing:** every push to `main` rebuilds the blog, checks the links and publishes (`.github/workflows/site.yml`).
  A new page folder also goes in the list in `blog/check_links.py`.
