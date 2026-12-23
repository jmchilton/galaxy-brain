Launchers for notes in the wf_foundry agent dir; format in [LAUNCHERS.md](../_shared/LAUNCHERS.md#agent-launchers).

## ☀️ Good morning
name: wf-morning
profile: Sonnet (medium)
routine: true
icon: sun

Run ./GOOD_MORNING.md

## ⏱️ Tick
name: wf-tick
profile: Sonnet (medium)
routine: true
icon: timer

Run ./TICK.md, then finish per ../_shared/QUIET_FINISH.md.

## 📥 Pick up backlog
name: wf-backlog

Run ./PICKUP_BACKLOG.md

## 🧪 Test pipeline
name: wf-test

Test a Foundry pipeline per ./TEST_PIPELINE.md. Pipeline: <user_input_here>. Scenario: <user_input_here>.

## 🧹 Recover disk
name: wf-disk
profile: Sonnet (high)

Run ../_shared/PROCESS_RECOVER_DISK.md

## 💭 Discuss this note
name: wf-note

Read {file} and wait for my questions about it.
