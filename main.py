import bpy
from createJetway import Jetway
from clearObject import ClearScene

######## This file acts as the main file, think of c++, other files functions will be call in here
class Main:
    def __init__(this):
        pass

    def CreateAndPositionCamera(this):
        pass

    def CreateAirport(this): #### Combine airport components together
        pass

    def MainFunction(this):
        ClearScene() #### start with clear the scene

        #### Toon shading uses Eevee. Show it in the viewport when the task opens.
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_EEVEE"
        scene.view_settings.view_transform = "Standard"
        for screen in bpy.data.screens:
            for area in screen.areas:
                if (area.type == "VIEW_3D"):
                    area.spaces.active.shading.type = "MATERIAL"

        gangwayLength = 10 #### the one connected to terminal
        jetwayOut = 30  #### Extra reach toward the aircraft, in meters

        this.jetway = Jetway(gangwayLength=gangwayLength)
        this.jetway.CreateJetway(jetwayOut=jetwayOut)
        this.jetway.SetPitchAngle(0)
        this.jetway.SetCanopyAngle(20)

if __name__ == "__main__":
    mainFunc = Main()

    mainFunc.MainFunction()
