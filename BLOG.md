# Sun Sep 11 12:07:15 EDT 2022
Technical decisions
1. Python
2. OpenAI Gym
3. Board implemented as Graph
4. Spektral
5. Require acyclic paths, no branching
  - need 'ends' for classic game logic
  - need one-in-one-out max for doubling-upon-merge to work
  - could add rotations, mul
