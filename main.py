import bpy
from createAirportTerminal import AirportBuilding
from clearObject import ClearScene

######## This file acts as the main file, think of c++, other files functions will be call in here
class Main:
    def __init__(this):
        pass

    def UseEVEE(this):
        #### Toon shading uses only Eevee (material works, but shading not work),
        ##### so this one will force the program to use EVEE mode
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.view_settings.view_transform = "Standard"
        for screen in bpy.data.screens:
            for area in screen.areas:
                if (area.type == "VIEW_3D"):
                    area.spaces.active.shading.type = "MATERIAL"

    def CreateAndPositionCamera(this):
        pass

    ###### call this function inside the main function
    def CreateAirport(this, terminalWidth=100, pierLength=24.0, jetwaysPerSide=None):
        this.AirportConfiguration(terminalWidth, pierLength, jetwaysPerSide)

    ######## The airport include the pier and main terminal
    def AirportConfiguration(this, terminalWidth=120, pierLength=24.0, jetwaysPerSide=None):
        this.terminal = AirportBuilding(name="Main_Terminal", width=terminalWidth)
        this.piers = this.terminal.CreatePier(pierLength=pierLength, jetwaysPerSide=jetwaysPerSide)
        this.terminal.CreateStructure()

    def MainFunction(this):
        ##### You can change all the parameters here
        ClearScene() #### start with clear the scene
        this.UseEVEE()

        terminalWidth = 500
        pierLength = 150  #### How far each pier extends from the terminal, in meters
        jetwaysPerSide = 2 #### Jetway in one side
        this.CreateAirport(terminalWidth, pierLength, jetwaysPerSide)

        gangwayLength = 5 #### the one connected to terminal
        jetwayOut = 10  #### Extra reach toward the aircraft, in meters
        jetwaypitch = 0  #### Jetway elevation

        #### Connecting jetways to pier
        this.jetways = this.terminal.ConnectJetwayToPier(gangwayLength, jetwayOut)
        for jetway in this.jetways:
            jetway.SetPitchAngle(jetwaypitch)
    
if __name__ == "__main__":
    mainFunc = Main()
    mainFunc.MainFunction()
