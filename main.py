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

        gangwayLength = 3 #### the one connected to terminal
        JetwayLength = 25 ### Length of each bridge section
        jetwayOut = 15  #### How far the inner tunnel slides out, up to JetwayLength

        this.jetway = Jetway(gangwayLength=gangwayLength, JetwayLength=JetwayLength)
        this.jetway.CreateJetway(jetwayOut=jetwayOut)

if __name__ == "__main__":
    mainFunc = Main()
    mainFunc.MainFunction()
