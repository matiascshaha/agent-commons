# Command-line tools and setup scripts

How the code is arranged decides what the person at the terminal goes through, so arrange it
for them.

Read and check every input before changing anything. A run that fails halfway leaves the
person with a half-built state they have to understand before they can try again, so all the
ways it can fail on bad input belong at the start.

Make every step safe to run twice. Each step first looks at whether its work is already done.
Then a failed or interrupted run is fixed by running the same command again, which is the only
fix most people will try.

Turn errors into messages in one place, at the top of the command. Each message says what went
wrong and what to do next, in the person's terms. Errors written where they happen come out in
a different voice each time, and half of them are stack traces.

Anything the tool asks can also be given as an option, and it asks only when a person is at the
terminal. Otherwise it cannot run from a script or in CI.

Results go to standard output and everything else to standard error, with a non-zero exit code
on failure, so the tool can be used inside another command.
