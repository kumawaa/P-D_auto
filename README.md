# P-D_automate
This is the first project I'm trying to play around. Co-designed with claude.

Some dungeons in this game is easy but time-consuming. So, I'm trying to automate the gameplay. Currently, I've successfully implement the easiest solution with a team. Simply click a button and drag an orb to the next slot. If my parties' awakening powers got locked, it could click another button to clear the debuff.

Demonstration:
Solving board with all colors:
<div>
  <video src="https://github.com/user-attachments/assets/32cfe72d-d090-471c-a8d0-e23abee73d6d" width="100%"></video>
</div>


<div align="center">
Solved board before vs after:
------------------------------------
  <img src="https://github.com/user-attachments/assets/7e85b505-b941-4f39-996b-fad5566d60f4" width="300" alt="Before" />
  <img src="https://github.com/user-attachments/assets/ba25e438-2301-4b5a-a897-1a6b16824a16" width="340" alt="Rainbow After" />
</div>

    
Next step, implement another team that scans the board and find the path with maximum combo.
- Scans board and save every orb and its location (done)
- research algorithms particularly for orb colors (done)
- implement different orb swapping strategies/algo to common teams


Reflections (ongoing):
Board's state (ok to move / not ok to move)
    - Using time sleep -> HSV mean -> HSV brightness
Image characteristics
    - size / clarity matters in object detection (template match)
Algorithm
    - beam search over BFS (nearly instant finding a solution)
    - 4 directions over 8 to simplfy algo
    - design heuristic function (score: color with least # orbs > main 5 colors > heart)
Codebase
    - Think more before actual coding
    - better documentation



Future modifications:
- Include videos for demonstrations (for the 2 teams)
- include more orb kinds
- certain roulette position that changes the orb continuously
- create database to store info for quick identification of ability and team strategy
- app with a good UI for general purpose automation


Reference resources:
https://cory.li/puzzle-and-dragons/#core-gameplay
https://github.com/Cixelyn/pndsolver
https://github.com/kennytm/pndopt
Youtube
