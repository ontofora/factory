# Review

How to judge a design, a diff or existing code against [SKILL.md](SKILL.md).

1. **Look at the whole first.** What does each module hide, and who calls whom? Would you cut it like this, knowing what is known now?
2. **Read the call sites**, then the interfaces, then the inside.
3. **Follow the signs.** A sign is a reason to look, not a finding.
4. **Test each finding.** A real one has both:
   - **What it costs, shown**: the places that the next likely change has to touch, and why that change is likely; what someone has to read or remember to get this right; or what goes wrong for someone who does not know it. Quote the line, count the call sites, name the files.
   - **What would remove it**: the smallest change that takes the complexity away, and no smaller. When the interface is wrong, the fix is at the interface, even if that makes the diff bigger. A flag, a wrapper or a special case leaves the problem where it is.

Without both it is taste: leave it out. With both it is a finding, even when no principle names it. Leave out what the project endorses and what its tools check. Nothing found is a normal result.

Code that you wrote yourself looks better to you than it is: when it matters, ask an agent with a fresh context.
