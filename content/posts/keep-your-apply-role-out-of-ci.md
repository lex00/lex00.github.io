---
title: "Keep your apply role out of CI"
date: 2026-12-28
draft: false
featured_image: "img/apply-role-path-lite.svg"
share_image: "img/apply-role-path-share.png"
---

[terragucci](https://intentius.io/terragucci/) and [plywood](https://intentius.io/plywood/) run each apply on a machine of its own, in your account, so your CI's jobs never hold the apply role. The machine is a [Fly Machine](https://fly.io/), an AWS CodeBuild build or a Kubernetes Job, and it starts for the apply.

One setting turns it on. It names the kind of machine and the applies that move to it, so production can apply on a machine while every other environment stays on the runner.

terragucci does this for Terraform and OpenTofu, and plywood for Pulumi. Both are built on [chant](https://intentius.io/chant/), which does the same for any other tool's pipeline.

## Your pipeline stays the same

The pipeline plans, posts the plan or the Pulumi preview, and settles its gate as before, on GitHub, GitLab or Forgejo. After the gate, one job starts the machine and waits for it. That job holds the credential that starts a machine, and no cloud role.

## An unapproved plan is refused

The machine clones the repository and reads the recorded decision and its approval before it takes the cloud role. Then it plans or previews the same commit again, and applies only when the result matches the approved one.

| Case | Result |
|---|---|
| Approved plan, unchanged | applies |
| Decision or approval missing from the record | refused, exit 3 |
| Plan that moved after its approval | refused, exit 4 |

## Your IAM stays in charge

A Fly Machine or a Kubernetes Job takes the role with its own OIDC token, and a CodeBuild build uses its project's service role. No cloud key is stored. The role is one you already govern, and your organization's policies bound it.

## Start-up time

| Machine | Seconds to the first step |
|---|---|
| Fly Machine from a [pool](https://intentius.io/chant/lexicons/fly/runtime/#a-pool-of-stopped-machines) | 18 |
| New Fly Machine | 22 |
| CodeBuild build | 45 to 71 |

The Fly rows are medians of five and six runs on a Machine with 1 CPU and 2 GB.

## Start here

- Terraform or OpenTofu: [Choose where applies run](https://intentius.io/terragucci/guides/choose-where-applies-run/)
- Pulumi: [Choose where updates run](https://intentius.io/plywood/guides/choose-where-updates-run/)
- Another tool, or your own pipeline: [chant's waves](https://intentius.io/chant/guide/op-waves/)
- See it refuse a fabricated approval: [Apply on a separate machine](https://intentius.io/tutorials/apply-on-a-machine/), a tutorial that runs on a local emulator with no account, then on a real Fly Machine for under a cent.

The credential that starts the machine can run any command with the machine's role, so guard it as you guard the role. [Choosing where an apply runs](https://intentius.io/chant/reference/security-apply-locations/) lists the threats each location stops and the access that stays open.
