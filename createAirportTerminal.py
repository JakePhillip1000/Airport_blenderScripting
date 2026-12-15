import bpy
import math
from abc import ABC, abstractmethod

from meshGenerator import MeshGenerator
from createJetway import Jetway
from materialConfig import ToonMaterial

class AirportMaterials:
    def __init__(this):
        this.concrete = ToonMaterial("Airport_Concrete", color=(0.75, 0.86, 0.96), shadowColor=(0.23, 0.30, 0.52))
        this.panel = ToonMaterial("Airport_Panel", color=(1.0, 0.86, 0.69), shadowColor=(0.48, 0.34, 0.48))
        this.glass = ToonMaterial("AirportGlass", color=(0.37, 0.84, 1.0), alpha=0.86, shadowColor=(0.14, 0.37, 0.63))
        this.window = ToonMaterial("AirportWindowFrame", color=(0.23, 0.43, 0.63), shadowColor=(0.07, 0.12, 0.25))
        this.floor = ToonMaterial("AirportFloor", color=(0.73, 0.76, 0.88), shadowColor=(0.27, 0.30, 0.48))
        this.roof = ToonMaterial("AirportRoof", color=(0.49, 0.62, 0.88), shadowColor=(0.21, 0.24, 0.44))
        this.trim = ToonMaterial("Airport_Coral_Trim", color=(1.0, 0.46, 0.36), shadowColor=(0.50, 0.19, 0.28))

    def CreatePierGlassPalette(this):
        sky = ToonMaterial("Pier_Glass_Sky", color=(0.40, 0.86, 1.0), alpha=0.86, shadowColor=(0.14, 0.40, 0.69))
        mint = ToonMaterial("Pier_Glass_Mint", color=(0.33, 0.97, 0.85), alpha=0.86, shadowColor=(0.10, 0.46, 0.53))
        lilac = ToonMaterial("Pier_Glass_Lilac", color=(0.67, 0.71, 1.0), alpha=0.86, shadowColor=(0.33, 0.33, 0.69))
        aqua = ToonMaterial("Pier_Glass_Aqua", color=(0.43, 0.93, 0.98), alpha=0.86, shadowColor=(0.16, 0.48, 0.66))
        return (sky, mint, lilac, aqua)

##### This is abstract class... this class will be implemented later
class CreateAirportStructure(ABC):
    def __init__(this, name, location):
        this.name = name
        this.materials = AirportMaterials()

        ##### Create the scene collection
        this.collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(this.collection)

        ##### Create the shared meshes, by calling another class
        this.cubeMesh = MeshGenerator.CreateCubeMesh(f"{name}_cube")
        this.cubeMesh.materials.append(this.materials.concrete.GetMaterials())

        ##### Cretae the root object, esp. parent object
        this.rootObject = this.CreateEmpty(f"{name}_root", location=location)

    @abstractmethod
    def CreateStructure(this):
        pass ##### This will be implement later

    def CreateEmpty(this, name, parent=None, location=(0,0,0)):
        obj = bpy.data.objects.new(name, None)
        this.collection.objects.link(obj)

        obj.parent = parent
        obj.location = location
        obj.empty_display_type = "PLAIN_AXES"
        obj.empty_display_size = 0.5

        return obj

    #### Create the cubebox by calling cube mesh function
    def CreateBox(this, name, parent, location, dimensions, material):
        obj = bpy.data.objects.new(name, this.cubeMesh)
        this.collection.objects.link(obj)

        obj.parent = parent
        obj.location = location
        obj.scale = dimensions
        obj.material_slots[0].link = "OBJECT"
        obj.material_slots[0].material = (material.GetMaterials())

        return obj

##### This is inherited class from abstract class
class AirportBuilding(CreateAirportStructure):
    def __init__(this, name="Airport", location=(0,0,0), width=40.0):
        if (width < 4.0):
            print("The airport is too short")

        super().__init__(name, location)
        this.width = width
        this.depth = 16.0
        this.floorCount = 3
        this.glassFloorIndex = 1
        this.glassSides = (-1, 1)
        this.glassPalette = ()
        this.glassIndex = 0
        this.pierOpenings = []
        this.pierRoofHeight = 0.0
        this.piers = []
        this.jetways = []
        this.jetwayStations = []
        this.jetwayOffset = 0.0
        this.jetwayOpeningWidth = 3.0
        this.openEnds = ()
        this.floorHeight = 4.0
        this.windowScale = 1.0
        this.panelWidth = 4.0
        this.pillarWidth = 0.4
        this.wallThickness = 0.25
        this.overhang = 0.6

        this.generated = False

    #### Create the pier out from the terminal and leave the space for each jetway (not direcly opposite)
    def CreatePier(this, pierWidth=12.0, pierLength=24.0, jetwaysPerSide=None):
        if (this.piers):
            return this.piers
        if (this.generated):
            print("Too short width")
        if (pierLength < 4.0):
           print("Too short length")

        gateSpacing = 10.0
        gateCount = int(pierLength / gateSpacing)
        if (jetwaysPerSide is not None):
            if (not isinstance(jetwaysPerSide, int) or jetwaysPerSide < 0):
               print("Jetway should be number")

            gateCount = jetwaysPerSide
            if (gateCount > 0):
                gateSpacing = pierLength / gateCount
                
                if (gateSpacing < this.jetwayOpeningWidth + 1.0):
                    print("The pier is too short")
        firstGate = -(gateCount - 1) * gateSpacing / 2
        
        #### Leave the space between jetways
        endClearance = (pierLength - (gateCount - 1) * gateSpacing - this.jetwayOpeningWidth) / 2
        gateOffset = min(gateSpacing / 4, endClearance - 0.45)

        #### 40m = 1 pier
        pierCount = max(1, int(this.width / 150))
        spacing = this.width / pierCount
        if (pierWidth < 3.0 or pierWidth > spacing - 1.0):
           print("Invalid")

        firstPier = -this.width / 2 + spacing / 2
        pierFloor = 4.3
        this.rootObject.location = (-pierLength - this.depth / 2, -firstPier, pierFloor - this.floorHeight)
        this.rootObject.rotation_euler.z = math.radians(90)
        this.glassSides = (-1,)
        this.windowScale = 2.0
        #### White walls and neutral gray toon shadows for the main terminal.
        this.materials.panel.shadowColor = (0.42, 0.42, 0.42)
        this.materials.panel.SetColor((0.96, 0.96, 0.96))
        this.materials.concrete.shadowColor = (0.28, 0.28, 0.28)
        this.materials.concrete.SetColor((0.75, 0.75, 0.75))
        this.materials.floor.shadowColor = (0.25, 0.25, 0.25)
        this.materials.floor.SetColor((0.64, 0.64, 0.64))
        pierGlass = this.materials.CreatePierGlassPalette()

        for index in range(pierCount):
            pierY = index * spacing
            this.pierOpenings.append((firstPier + pierY, pierWidth))

            pier = AirportBuilding(name=f"Pier_{index + 1}", location=(-pierLength / 2, pierY, pierFloor), width=pierLength)
            pier.depth = pierWidth
            pier.glassPalette = pierGlass
            pier.floorCount = 1
            pier.glassFloorIndex = 0
            pier.overhang = 0.0
            pier.openEnds = (-1,)
            pier.jetwayOffset = gateOffset
        
            #### Same gate position for all gates
            for gate in range(gateCount):
                pier.jetwayStations.append(firstGate + gate * gateSpacing)

            pier.CreateStructure()
            this.piers.append(pier)
            this.pierRoofHeight = pier.floorHeight + 0.3

            #### Join the box for those opening, esp the jetway and terminal
            pier.CreateBox("Terminal_Pier_Threshold", pier.rootObject, (-pierLength / 2, 0, 0.1), (pier.wallThickness * 2, pierWidth, 0.2), pier.materials.floor)
            pier.CreatePierSupports(pierFloor)

        return this.piers

    ##### This is the pier stand (the one that connect to the ground)
    def CreatePierSupports(this, height):
        supportCount = math.ceil(this.width / 20)
        spacing = this.width / supportCount
        baseHeight = 0.35
        capHeight = 0.40
        beamHeight = 0.45
        columnHeight = height - baseHeight - capHeight - beamHeight
        baseWidth = min(1.8, this.depth / 2 - 0.1)
        concrete = this.materials.concrete
        panel = this.materials.panel

        for index in range(supportCount):
            x = -this.width / 2 + (index + 0.5) * spacing
            support = this.CreateEmpty(f"Pier_Support_{index + 1}", this.rootObject, (x, 0, -height))
            for side in (-1, 1):
                y = side * this.depth / 4
                this.CreateBox("Pier_Footing", support, (0, y, baseHeight / 2), (1.8, baseWidth, baseHeight), panel)
                this.CreateBox("Pier_Column", support, (0, y, baseHeight + columnHeight / 2), (1.0, 0.95, columnHeight), concrete)
                this.CreateBox("Pier_Column_Cap", support, (0, y, height - beamHeight - capHeight / 2), (1.45, 1.25, capHeight), panel)

            this.CreateBox("Pier_Crossbeam", support, (0, 0, height - beamHeight / 2), (1.45, this.depth - 0.5, beamHeight), concrete)

    def ConnectJetwayToPier(this, gangwayLength=10.0, jetwayOut=20.0):
        if (this.jetways):
            return this.jetways

        for pier in this.piers:
            pierLocation = pier.rootObject.location
            gate = 1
            for station in pier.jetwayStations:
                for side in (-1, 1):
                    x = pierLocation.x + station + side * pier.jetwayOffset
                    y = pierLocation.y + side * pier.depth / 2
                    sideName = "Left"

                    if (side == 1):
                        sideName = "Right"

                    name = f"{pier.name}_Gate_{gate}_{sideName}"
                    jetway = Jetway(name=name, location=(x, y, 0), gangwayLength=gangwayLength, tunnelWidth=pier.jetwayOpeningWidth, floorHeight=pierLocation.z + 0.2)
                    jetway.rootObject.rotation_euler.z = math.radians(side * 90)
                    jetway.CreateJetway(jetwayOut=jetwayOut)
                    jetway.SetCanopyAngle(20)
                    this.jetways.append(jetway)
                gate = gate + 1

        return this.jetways

    def CreateStructure(this):
        if (this.generated):
            return this.rootObject

        for i in range(this.floorCount):
            this.CreateFloor(i)

        this.CreateRoof()
        this.generated = True
        return this.rootObject

    def CreateFloor(this, floorIndex):
        floorZ = floorIndex * this.floorHeight
        height = this.floorHeight
        extraHeight = this.floorHeight * (this.windowScale - 1.0)
        if (floorIndex == this.glassFloorIndex):
            height = height + extraHeight

        if (floorIndex > this.glassFloorIndex):
            floorZ = floorZ + extraHeight
        floorParent = this.CreateEmpty(f"Floor_{floorIndex + 1}", this.rootObject, (0,0, floorZ))
        floorDepth = this.depth

        if (floorIndex == this.floorCount - 1):
            floorDepth = this.depth + this.overhang * 2

        ### Create the floor slab and the front and back exterior
        slabWidth = this.width - 2 * this.wallThickness
        slabDepth = floorDepth - 2 * this.wallThickness
        this.CreateBox("FloorS", floorParent, (0,0,0.1), (slabWidth, slabDepth, 0.2), this.materials.floor)
        for side in (-1, 1):
            hasGlass = floorIndex == this.glassFloorIndex and side in this.glassSides
            this.CreateFrontBackExterior(floorParent, floorDepth, side, hasGlass, height)

        #### Creatin left and right walls
        this.CreateSideWalls(floorParent, floorDepth, height)
        return floorParent

    def CreateFrontBackExterior(this, parent, depth, side, hasGlass, height):
        wallY = side * (depth / 2 - this.wallThickness / 2)
        facade = this.CreateEmpty("Facade", parent, (0, wallY, 0))

        wallStart = -this.width / 2
        if (hasGlass):
            for center in this.jetwayStations:
                station = center + side * this.jetwayOffset
                halfOpening = this.jetwayOpeningWidth / 2
                this.CreateFacadePanels(facade, wallStart, station - halfOpening, side, hasGlass, height)

                roofHeight = 0.2 + 2.8 + 0.07
                headerHeight = height - roofHeight
                this.CreateBox("Pier_Jetway_Header", facade, (station, 0, roofHeight + headerHeight / 2), (this.jetwayOpeningWidth, this.wallThickness, headerHeight), this.materials.panel)
                this.CreateBox("Pier_Jetway_Threshold", facade, (station, 0, 0.12), (this.jetwayOpeningWidth, this.wallThickness, 0.16), this.materials.floor)
                wallStart = station + halfOpening

            for center, openingWidth in this.pierOpenings:
                this.CreateFacadePanels(facade, wallStart, center - openingWidth / 2, side, hasGlass, height)
                headerHeight = height - this.pierRoofHeight
                
                if (headerHeight > 0):
                    headerZ = this.pierRoofHeight + headerHeight / 2
                    this.CreateBox("Terminal_Pier_Header", facade, (center, 0, headerZ),
                                   (openingWidth, this.wallThickness, headerHeight), this.materials.panel)
                wallStart = center + openingWidth / 2

        this.CreateFacadePanels(facade, wallStart, this.width / 2, side, hasGlass, height)

        return facade

    def CreateFacadePanels(this, parent, start, end, side, hasGlass, height):
        length = end - start
        targetWidth = this.panelWidth
        if (hasGlass):
            glassWidth = (this.panelWidth - this.pillarWidth) * this.windowScale
            targetWidth = glassWidth + this.pillarWidth
        
        panelCount = math.ceil(length / targetWidth)
        panelWidth = length / panelCount

        for index in range(panelCount):
            x = start + (index + 0.5) * panelWidth
            this.CreateWallSection(parent, x, side, hasGlass, panelWidth, height)

    def CreateWallSection(this, parent, x, side, hasGlass, width, height):
        centerZ = height / 2

        if (not hasGlass):
            this.CreateBox("WallPanel", parent, (x, 0, centerZ),  (width - 0.015, this.wallThickness, height), this.materials.panel)
            return

        #### The second-floor glass and its pillars run from floor to ceiling.
        windowWidth = width - this.pillarWidth
        pillarX = x + width/2 - this.pillarWidth/2
        this.CreateBox("ConcretePillar", parent, (pillarX, 0, centerZ), (this.pillarWidth, this.wallThickness, height), this.materials.concrete)
        windowX = x - this.pillarWidth / 2
        this.CreateWindow(parent, windowX, centerZ, windowWidth, side, height)

    def CreateWindow(this, parent, x, z, width, side, height):
        windowParent = this.CreateEmpty("Window", parent, (x, 0, z))
        frameSize = 0.055
        frameY = side * 0.025

        ### glass window
        glass = this.materials.glass
        if (this.glassPalette):
            glass = this.glassPalette[this.glassIndex]
            this.glassIndex = (this.glassIndex + 1) % len(this.glassPalette)
        this.CreateBox("Glass", windowParent, (0,0,0), (width, 0.06, height), glass)

        for dir in [-1, 1]: ###### Creating the top and bottom frames using loop
            frameZ = dir * (height/2 - frameSize/2) 
            this.CreateBox("HorizontalFrame", windowParent, (0, frameY, frameZ), (width, 0.08, frameSize), this.materials.window)

        for dir in [-1, 1]: #### creating the left and right frame
            frameX = dir * (width/2 - frameSize/2)
            this.CreateBox("VerticalFrame", windowParent, (frameX, frameY, 0), (frameSize, 0.08, height), this.materials.window)

        for i in range(1, 3): #### Window will have 3 sections (divide into 3 sections)
            frameX = -width/2 + i * width/3
            this.CreateBox("WindowDivider", windowParent, (frameX, frameY, 0), (frameSize, 0.08, height), this.materials.window)

        return windowParent

    def CreateSideWalls(this, parent, depth, height):
        for side in [-1, 1]:
            if (side in this.openEnds):
                continue
            x = side * (this.width/2 - this.wallThickness/2)
            this.CreateBox("SideWall", parent, (x, 0, height / 2), (this.wallThickness, depth, height), this.materials.concrete)

    def CreateRoof(this):
        roofZ = this.floorCount * this.floorHeight + this.floorHeight * (this.windowScale - 1.0)
        roofDepth = this.depth + this.overhang * 2
        roofWidth = this.width + 0.2
        slabHeight = 0.3
        borderHeight = 0.3
        borderThickness = 0.2
        borderZ = slabHeight + borderHeight / 2
        roofParent = this.CreateEmpty("Roof", this.rootObject, (0,0, roofZ))
        this.CreateBox("RoofSlab", roofParent, (0, 0, slabHeight / 2),  (roofWidth, roofDepth + 0.3, slabHeight), this.materials.roof)

        #### The borders sit on top of the slab
        for side in (-1, 1):
            this.CreateBox("RoofBorder", roofParent, (0, side * roofDepth / 2, borderZ),  (roofWidth, borderThickness, borderHeight), this.materials.trim)

        #### Fit the side borders between the front and back borders
        sideLength = roofDepth - borderThickness
        for side in (-1, 1):
            this.CreateBox("RoofSideBorder", roofParent, (side * this.width / 2, 0, borderZ), (borderThickness, sideLength, borderHeight), this.materials.trim)
