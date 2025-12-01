[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/gs2WLCJD)
# Term Project: Mini battles
## Author: mcpham

## Project Proposal

The proposal should include the following components:
### Project Description
_The name of the term project and a short description of what it will be_
This project is a 2 player name, based on the famous mobile title _Battle of Polytopia_. The game consist of 

- Buildings that generate money to summon units
- Various type of units, such as swords, archer, shield, catapult, canon, and super unit FAISAL
- The game will revolve around ROADS. units can build roads, and roads will belong to the team with the nearest building to it. 
- A team wins if:
+ They take all building
+ They have more roads claimed after 100 turns

### Competitive Analysis

- The game is simillar to _Battle of Polytopia_, however the different win condition will bring up interesting new tactics.

### Structural Plan

I rewrote all drawing and structure all objects as part of a tree to better handle moving, rotating, scaling, add/remove objects.

The objects Hiearchy:
- main
+ Game, Menu (will be added later)
+ Board, HUD elements
+ Tiles, Units, Buttons
+ Tile componnts, Unit components, Shapes
+ Basic classes and animations

### Algorithmic Plan

The game will use lots of smooth animations that makes it feel like a polished mobile game.

The game implements auto tech tree formation and a robust unit / building classes that allows easy adding more units/building/upgrades

Implements longest path in a DAG and drawing graph on a plane.

### Timeline Plan

- Unit menu that allows healing and building new stuff
- More sprites
- Ranged units
- More upgrades

### Module List

- Cmu Graphics and builtin python libraries

### Video demo link
https://youtu.be/NG3MXF4O6ZM

### Credits:

- Camel Sprite: Gemini (Nano Banana Pro)
- Faisal Unit: Faisal (Sprite)
- Moral support: Adam
- Faisal Unit summon effect: Faisal, Sophia, Aadarsh
- All other sprites: Minh Pham
- All code: Minh Pham
- Cmu-graphics: not me

