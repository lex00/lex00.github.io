---
title: "Flame graphing the leftness of infra tooling"
date: 2026-07-27
featured_image: "img/leftness-cover.svg"
draft: true
---

Last month I claimed [chant](https://intentius.io/chant/) sits to the left of other infra toolchains when it comes to execution.

{{< figure src="/img/leftness-cartoon.svg" alt="Two bars. In the cdk synth bar your code and its infrastructure library execute from almost the start until the plan exists. In the chant build bar the tool reads your files like a recipe without cooking it and your program never runs." >}}

To prove this claim I wrote the same small app for both CDK and chant and verified both produce the same resources. Then I ran each tool with Node's profiler recording.

A recording reads from left to right, with time on the X axis. Every block is code that ran, and highlighted blocks are caused by *your* app, meaning your files, plus the infrastructure library they pull in.

Here are both runs, same recorder, same lighting rule:

{{< figure src="/img/leftness-pair.svg" alt="Two recorded timelines stacked. The cdk synth strip is mostly bright: user code and aws-cdk-lib executing from a marker near the left edge to the end. The chant build strip below is busy but uniformly dim: nothing qualifies as user code executing." >}}

The top strip is CDK. The yellow line near the left edge is your program starting, and from there the strip stays lit to the end. Everything CDK knows about your infrastructure it learned by running your program and watching what it constructs. Zoom in and you can read it happening:

{{< figure src="/img/leftness-cdk-resource.svg" alt="A magnified section of the cdk synth recording showing constructor frames named ItemsStack, Table2, Role2 and Function2 highlighted." >}}

`Table2` is your database table. `Role2` is your IAM role. `Function2` is your Lambda. Each one came into existence because a constructor executed inside `cdk synth`. 

This is CDK's design. There is no way to know what a CDK app builds without running it, which means whatever your program does happens *before* the tool knows what it's looking at.

The bottom strip is chant, and it's just as busy, but nothing lights up. It isn't a lucky sample from a profiler that happened to look away: the build refuses to finish unless it can account for every file without running it.

Don't take the pictures' word for it. Both recordings are live in [spicypath](https://github.com/INTENTIUS/spicypath), my profile viewer. Nothing to install and no login:

- [The CDK recording](https://spicypath.intentius.workers.dev/leftness-cdk), with a marker on the moment your app starts.
- [The chant recording](https://spicypath.intentius.workers.dev/leftness-chant) answers the same search with 0 matches because nothing qualifies.

One caveat, this works for files written in chant's supported style. Files that are deliberately programs still run, in a sandbox, with intention. The part of your repo left of the execution line is exactly the part that describes infrastructure rather than computes it.

Everything regenerates from committed inputs and the procedure lives in [the harness](https://github.com/INTENTIUS/chant/tree/main/test/leftness). No timing numbers anywhere in it, on purpose. This is not a benchmark.

## Read more

- [The far-left IaC tool](/posts/the-far-left-iac-tool/) makes the claim this post records
- [TypeScript as data](https://intentius.io/chant/concepts/typescript-as-data/) describes the supported style that makes reading-without-running possible
- [spicypath](https://spicypath.intentius.workers.dev/) is the viewer and it also eats your pprof and JFR and heap dumps
