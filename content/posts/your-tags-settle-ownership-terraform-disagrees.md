---
title: "Your tags settle ownership. Terraform disagrees."
date: 2026-12-25
draft: false
featured_image: "img/tags-settle-ownership-hero.jpg"
share_image: "img/tags-settle-ownership-share.png"
---

Infra tools that derive their targets are ignoring your ABAC.

The tool can see your ABAC, yet trusts its own record anyway.

![Seven things an expert says on the way to reading ownership from tags, each followed by the next question. The question after the fourth, how Terraform knows which resources are its own, turns the subject from access to ownership.](/img/abac-ownership-path.svg)

## Your ABAC

Your org has tags. It governs who may write them, and it fences roles by them. This is [ABAC](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction_attribute-based-access-control.html), attribute-based access control, and it is settled practice. A tag such as `team=payments` says who owns a resource, and the cloud checks it on every call.

## Three kinds of tool

Ask any tool where it gets its targets. There are three answers.

- Some are told. You hand them an ID and they act on it.
- Some select. A backup plan finds its volumes by tag on every run.
- Terraform derives. It works its targets out from your configuration and a record of its own earlier runs.

Your ABAC covers the first two in full. The role is fenced by tag, and the cloud checks each call. The third kind arrives with a list of its own. IAM decides whether a call is allowed, and the list decides which resources Terraform treats as its own.

## They see it, and ignore it

The derived list is the state file. For ownership, Terraform treats it as the authority. A resource belongs to a configuration because its state file lists it, and the team that can write the file owns everything in it.

Retag a resource to team B. It stays in team A's state, and team A's next apply still manages it. Terraform can read the tag, and for ownership it follows the file.

## The baggage ops

Here is why you should care. When the org changes, someone has to update the tool's record by hand. I call these baggage ops. An op is baggage when it meets three conditions.

1. An org event triggers it.
2. It changes the tool's record, and the infrastructure stays as it was.
3. A person has to do it.

Terraform has three of them, and each exists because the targets are derived.

| The op | The org event | The work |
|---|---|---|
| Migrate | An app changes teams | `terraform state mv`, with applies paused |
| Split | A team wants its own boundary | A new state file, then a migration into it |
| Queue and unlock | A team grows | Applies wait on one lock, and a stuck lock is cleared by hand |

Teams split the state to shorten the queue, and every split is one more boundary to migrate across.

## choudoufu selects, where Terraform derives

[choudoufu](https://intentius.io/choudoufu/) is a build of OpenTofu, the open source fork of Terraform, that selects its targets by tag on every run. It reads the tag on each resource before every action, and the tag says who owns it. An untaggable resource is found through its tagged parent.

So it is a selector now. Your ABAC already covers tools that are told and tools that select.

The same three org events get lighter.

| The org event | With the tag as the authority |
|---|---|
| An app changes teams | A tag edit, by a role trusted with both teams' tags |
| A team wants its own boundary | A tag fence in IAM, the kind you already run |
| A team grows | Applies to different resources all land |

## Where the lock went

Terraform's lock protects one shared file that every run rewrites. choudoufu keeps one small record per resource, so two applies to different resources both land. The backend stays, and ownership is decoupled from it.

One caveat. Two applies that change the same setting on one resource should still take turns, or the last one wins.

choudoufu fits an org that already governs who may write tags, and it inherits that answer from your IAM.

Your org already wrote ownership down. Infra tooling should read it from your ABAC tags, every time.

---

## Read more

- [Infrastructure change coordination](https://lex00.github.io/posts/infrastructure-change-coordination/)
- [Resource-level concurrency for Terraform](https://lex00.github.io/posts/resource-level-concurrency-for-terraform/)

## Sources

- ABAC on AWS: [Define permissions based on attributes with ABAC authorization](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction_attribute-based-access-control.html)
- The vendor-neutral definition: [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final)
- choudoufu markers and record writes: [identity](https://intentius.io/choudoufu/how-it-works/identity/), [locking](https://intentius.io/choudoufu/how-it-works/locking/)
