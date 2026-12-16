# P-D_automate
This is the first project I'm trying to play around. 

Some dungeons in this game is easy but time-consuming. So, I'm trying to automate the gameplay. Currently, I've successfully implement the easiest solution with a team. Simply click a button and drag an orb to the next slot. If my parties' awakening powers got locked, it could click another button to clear the debuff.

Next step, implement another team that scans the board and find the path with maximum combo.
- Scans board and save every orb and its location (done)
- research and study algorithms (to do)



Reflections (ongoing):
Difficult to determine the board's state (ok to move / not ok to move)
- Using time sleep -> HSV mean -> HSV brightness
Image characteristics
- RGB ? BGR?
- size / clarity matters in object detection (template match)
Codebase
- Think more before actual coding



Future modifications:
- Include videos for demonstrations (for the 2 teams)
- include more orb kinds
- certain roulette position that changes the orb continuously


Reference resources:
https://cory.li/puzzle-and-dragons/#core-gameplay
https://github.com/Cixelyn/pndsolver/blob/master/lib/solver.py
Youtube (keywords: computer vision)
