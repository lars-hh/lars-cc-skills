# Only the structure

The question is: what about the way this is built makes the next change harder than it has to
be? At most three answers, no report, no issues, no files in the project. An old, tangled part
that nobody has touched for a year is no answer.

1. **Look where building goes on.** First find the state in use, as in step 1.1 of `SKILL.md`; it is
   often another checkout. Then what the owner names, otherwise `measure.sh code <that checkout>`:
   what changes most, and above all what changes together although it lies in different folders.
   If the project has been resting and the owner names nothing, say so and advise against a
   rebuild for now.
2. **Read what was decided** in the decisions, the comments that give reasons and unmerged
   branches. Propose something against a decision only if its reason is gone, and say so.
3. **Follow one real change of the last weeks** from the caller on. Which files did somebody
   have to know and touch? Four patterns:
   - **Passing on:** a piece that does little more than hand over what it was given.
   - **Scattered knowledge:** one rule that every caller has to know.
   - **Built in stock:** a layer for variants of which there is only one. A stand-in that only
     tests use counts as a second one.
   - **Tested past the problem:** the parts have tests, but the errors were in how they are put
     together.
4. **Imagine it gone.** If the complexity goes with it, it only passed things on. If it comes
   back at several callers, it carries something and stays. With scattered knowledge ask the
   other way round: would one piece with few entrances take the rule in completely? Read and
   count all callers for that, also those from outside: configuration, scheduled jobs, other
   repositories.
5. **Choose.** What saves most in coming changes first. Each needs a proof from step 1 or 3 that
   it slows things down today, and has to be possible in small steps without changing what the
   program does. If none holds, say so in one sentence. A rebuild nobody needs costs more than it
   brings.

Show each with a picture of two halves, today and afterwards: boxes with the real names, arrows
only where something is really called, at most eight boxes a half, what goes away in red. Use
what your host can show in the conversation, otherwise a text sketch.

```
**Aufbau von <project>**, Stand <commit>

**1. <what changes, in one sentence>**
Heute: <what you have to know or touch for one change, with places and counts>
Danach: <where it is then, and what goes away>
Risiko: <what can break, and which tests would notice today>

**Nebenbei gefunden:** <a real error, with its place; it is repaired separately, before>
<Which one shall we talk through? With a recommendation.>
```

End there. If the owner picks one, load `grill-with-docs` with the candidate, its places and its
risk. If they reject one for a reason that will still hold tomorrow and the project uses
`compass`, record it there as a decision, so that nobody proposes it again.
