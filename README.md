<h1>Procedual Airport & Jetway</h1>
<table>
  <tr>
    <td><img src="images/Airport1.png" alt="Airport1" width="420"></td>
    <td><img src="images/Airport2.png" alt="Airport2" width="420"></td>
  </tr>
  <tr>
    <td><img src="images/AirportJetway.png" alt="AirportJetway" width="420"></td>
    <td><img src="images/AirportJetwayNormal.png" alt="AirportJetwayNormal" width="420"></td>
  </tr>
</table>

<h2>The Main idea of this creation</h2>

<h2>Adjustable parameters in createJetway.py</h2>

<img src="images\JetwayClass.png" alt="JetwayClass">

- Inside this class, this create the jetway using CreateJetway() function (which can be found inside the Jetway class). The jetway include gangway, outer and inner tunnel, rotunda, stairs, wheel bogie and hydraulic lift. However these are the instance attributes inside Jetway class which can be adjustable
- "name" is the attribute for object name
- "location" = the location of jetway
- "gangwayLength" = How long the gangway is (the one conect to the terminal)
- "tunnelWidth", "tunnelHeight", "floorHeight" = height and width config of jetway body, floor and ceiling

<img src="images\JetwayOutFunc.png" alt="JetwayOutFunc">

- "jetwayOut" will controls how far the jetway slides out (the part that connect to the aircraft)

<img src = "images\SetCanopyAngleFunction.png" alt="SetCanopyAngleFunction">

- "angle" parameter will set the canopy angle

<img src="images\JetwayPitch.png" alt="JetwayPitch">

- "angle" parameter will raise or lower the jetway in y axis based on the integer input

<h2>Adjustable airport terminal and pier</h2>

<img src="images\CreateAirportBuilding.png" alt="AirportTerminalClass">

- This class is being inherited from the abstract class called CreateAirportStructure. The abstract class is the blueprint for other class to implement on. This contains some empty functions which another class "AirportBuilding" implemented on
- The class attribute "name" use for displaying the name of the airport terminal (can named with anything)
- The class attribute "width" are adjustable. 
- **When adjusting width, one pier will be added whent the terminal is 150m long**
- When the terminal is 150m long, there will be one pier, 300m, 2 piers, 450m, 3 piers...

<img src = "images\CreatePierFunction.png" alt="CreatePierFunction">

- This function use for creating the pier, it will automatically created.
- Pier is being created every 150m long terminal (150m = 1 pier, 300m = 2 piers...)
- "pierWidth" adjust the width of the pier
- "pierLength" adjust the length of the pier
- "JetwayPerSide" this control how many jetways are on each side of the pier, 0 = no jetways, 3 means 3 jetways per side
- The jetway will automatically connected to pier, and the jetway will not directly opposite...


