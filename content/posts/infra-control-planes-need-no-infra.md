---
title: "Infra control planes need no infra"
date: 2026-12-10
draft: false
featured_image: "img/database-golden-hammer.jpg"
share_image: "img/database-golden-hammer-share.png"
---

Control planes reveal your infra landscape. Sadly, they tend to bring their own infra along instead of leaning on the things your org already has.

Some engineers reflexively reach for the database + service combo as a literal golden hammer.

## How many ledgers do you need?

Your git history already records who changed what and who approved it. Whoever hosts it, a control plane in the apply path keeps a second copy, and with it:

- A second place where roles, approvals and audit are defined.
- A service that holds your cloud credentials, or a path to them.
- Another endpoint that has to be up to apply a change.

Your org already chose its runners and identity provider, and wrote the trust policies and approval rules to match. A workflow in your CI inherits those decisions. A control plane asks you to make them again.

## 1. Leases and delegation for pipelines

A lease lends the pipeline a credential for one run.

- Each job trades the forge's identity token for a cloud role. No cloud key is stored.
- Plan gets a read-only role and apply gets another, which trusts the default branch only.

Delegation means the one who asks is never the one who acts.

- A pull request plans with the read-only role. Its author can't apply it alone.
- A comment such as `/terragucci apply` is a request. The job that reads it holds no cloud credential. It checks the approval and the head, then starts the apply.
- The delegate is a CI job that lives for one run and gets its own lease.
- An approval covers one plan digest and is a row on a git branch.

## 2. Trade Terraform's and Pulumi's concurrency for the cloud's

Terraform and Pulumi put one lock in front of a whole state file or stack. The cloud already knows how to settle two writers.

- [choudoufu](https://intentius.io/choudoufu/) for OpenTofu and [plunge](https://intentius.io/plunge/) for Pulumi take no state lock. Each resource is a record, and every write is a conditional write to your bucket.
- Applies to different resources run side by side. On the same resource, the first lands and the second waits or is refused.
- A killed apply leaves nothing to release.
- Ownership is a tag on the resource, which any cloud tool can list and IAM can scope a role to.

No state lock and no lock service.

## 3. Your git forge already issues leases

Both points rest on the forge. It issues the identity token each job trades for a cloud role, and its settings decide who can merge. Rules are read from the base commit, so a pull request can't change the rules that judge it, and whoever can merge can. Those settings are usually changed by hand.

- A warden ([GitHub](https://intentius.io/github-warden/), [GitLab](https://intentius.io/gitlab-warden/), [Forgejo](https://intentius.io/forgejo-warden/)) keeps forge settings in a policy file. A change is a pull request, and the pipeline applies it.
- There is no state file. Each run reads the live settings and corrects what drifted.
- Deletes happen only where the policy says the warden owns the thing.
- The warden is a job in your CI, with no server.

A warden does hold a forge credential. It is a standing secret, and the one that can change the rules.

## The picture, without the machinery

- [behold](https://intentius.io/behold/) draws your estate as a graph from what you already have: Terraform and Kubernetes manifests, and Pulumi from a stack export.
- The graph needs no cloud account. You run it on your machine or in your CI.
- Given credentials, it also reads the cloud and diffs it against your files: drift per environment, a live cluster, an account's inventory. Those reads are read-only, made with the credentials of whoever started it.
- On a pull request it comments a diagram of what a Terraform change touches.
- It is Apache-2.0.

Its Deploy button is delegation. behold holds no credentials of its own. It starts the pipeline or committed operation you already have, which runs under its own lease. With neither, it runs chant as you. In a terragucci repo it offers no write at all.

## What stays yours

- How long a session lasts.
- What the read-only role can read.
- Who can edit the trust policy.

[terragucci](https://intentius.io/terragucci/) and [plywood](https://intentius.io/plywood/) are these pipelines for Terraform, OpenTofu and Pulumi, on GitHub, GitLab and Forgejo.

## Sources

- terragucci: [credentials and trust](https://intentius.io/terragucci/reference/pipeline/#credentials), [access and identity](https://intentius.io/terragucci/standards/access-and-identity/), [approvals as records](https://intentius.io/terragucci/concepts/approvals-as-records/), [apply before merge](https://intentius.io/terragucci/guides/apply-before-merge/), [locking and staleness](https://intentius.io/terragucci/concepts/locking-and-staleness/), [what your repository depends on](https://intentius.io/terragucci/reference/what-your-repository-depends-on/)
- plywood: [scope state and cloud access](https://intentius.io/plywood/guides/scope-state-access/), [locking and staleness](https://intentius.io/plywood/concepts/locking-and-staleness/)
- choudoufu: [resource-level concurrency](https://intentius.io/choudoufu/how-it-works/locking/), [identity markers](https://intentius.io/choudoufu/how-it-works/identity/)
- plunge: [concurrency](https://intentius.io/plunge/how-it-works/concurrency/), [pending operations and crashes](https://intentius.io/plunge/use/pending/)
- behold: [acting on it](https://intentius.io/behold/using/acting/), [Pulumi](https://intentius.io/behold/using/pulumi/)
- wardens in CI: [GitHub](https://intentius.io/github-warden/CI/), [GitLab](https://intentius.io/gitlab-warden/CI/), [Forgejo](https://intentius.io/forgejo-warden/CI/)
