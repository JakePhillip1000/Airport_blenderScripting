import bpy
import bmesh # pyright: ignore[reportMissingModuleSource] 
import math
from mathutils import Vector

from materialConfig import PrincipledMaterial, GlassMaterial, Emission

class MeshGenerator:
    @staticmethod
    def CreateMesh(name, vertices, faces):
        bm = bmesh.new()
        bmVerts = [bm.verts.new(v) for v in vertices]

        for face in faces:
            bm.faces.new([bmVerts[i] for i in face])

        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        
        return mesh

    @staticmethod ##### This one I get it from the lecture 2
    def CreateCubeMesh(name):
        vertices = [
            [-0.5, -0.5, -0.5],
            [ 0.5, -0.5, -0.5],
            [ 0.5,  0.5, -0.5],
            [-0.5,  0.5, -0.5],
            [-0.5, -0.5,  0.5],
            [0.5, -0.5,  0.5],
            [0.5,  0.5,  0.5],
            [-0.5,  0.5,  0.5]
        ]

        faces = [
            [3, 2, 1, 0],
            [4, 5, 6, 7],
            [0, 1, 5, 4],
            [1, 2, 6, 5],
            [2, 3, 7, 6],
            [3, 0, 4, 7]
        ]

        return MeshGenerator.CreateMesh(name, vertices, faces)

    @staticmethod
    def CreateAjustableCubeMesh(name, size=1.0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=size)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()

        return mesh

    @staticmethod
    def CreateCylinderMesh(name, segments=32, radius=0.5, height=1.0):
        vertices = []
        for z in (-height / 2, height / 2):
            for i in range(segments):
                angle = 2 * math.pi * i / segments
                vertices.append((radius * math.cos(angle), radius * math.sin(angle), z))

        faces = [list(reversed(range(segments))), list(range(segments, 2 * segments))]
        for i in range(segments):
            nextIndex = (i + 1) % segments
            faces.append((i, nextIndex, nextIndex + segments, i + segments))
        return MeshGenerator.CreateMesh(name, vertices, faces)

    @staticmethod
    def CreatePlaneMesh(name, size=1.0):
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size/2)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()

        return mesh

    @staticmethod 
    def CreateCurvedWallMesh(name, radius, height, startAngle, endAngle, segments=32):
        vertices = []
        faces= []

        for i in range(segments + 1):
            angle = startAngle + (endAngle - startAngle) * i / segments
            angle = math.radians(angle)

            x = radius * math.cos(angle)
            y = radius * math.sin(angle)

            vertices.append((x, y, 0))
            vertices.append((x, y, height))

        for i in range(segments):
            index = i * 2
            faces.append((index, index+2, index+3, index+1))

        return MeshGenerator.CreateMesh(name, vertices, faces)

class JetwayMaterials:
    def __init__(this):
        #### Main metal structure
        this.metal = PrincipledMaterial("Jetway_Metal", color=(0.19, 0.22, 0.25), metallic=0.75, roughness=0.35)

        #### Roof and floor exterior
        this.roofAndFloow = PrincipledMaterial("Jetway_Shell", color=(0.35, 0.38, 0.41), metallic=0.5, roughness=0.4)

        #### Blue-green glass panels
        this.glass = GlassMaterial("Jetway_Glass", color=(0.42, 0.72, 0.80), alpha=1.0, roughness=0.08, ior=1.45)

        #### The canopy (the one connected to the airplane)
        this.canopy = PrincipledMaterial("Jetway_Canopy", color=(0.035, 0.04, 0.045), roughness=0.95)

        #### Yellow hydraulic assembly
        this.yellow = PrincipledMaterial("Jetway_Hydraulic_Yellow", color=(0.65, 0.48, 0.025), metallic=0.25, roughness=0.45)
        #### Hydraulic piston
        this.chrome = PrincipledMaterial("Jetway_Chrome", color=(0.65, 0.68, 0.72), metallic=1.0, roughness=0.15)
        this.rubber = PrincipledMaterial("Jetway_Rubber", color=(0.025, 0.025, 0.025), roughness=0.9)
        
        #### Floor inside the jetway
        this.floor = PrincipledMaterial("Jetway_Floor", color=(0.23, 0.24, 0.25), roughness=0.85)

        #### Interior lighting
        this.light = Emission("Jetway_Light", color=(0.85, 0.93, 1.0), strength=3.0)

####### This class will include all the jetway structure and the components
class Jetway:
    def __init__(this, name="Jetway", location=(0, 0, 0), gangwayLength=1, extension=5.0,
                 tunnelWidth=3.0, tunnelHeight=2.8, floorHeight=4.5, panelLength=2.0):
        this.name = name
        this.gangwayLength = gangwayLength
        this.tunnelWidth = tunnelWidth
        this.tunnelHeight = tunnelHeight
        this.floorHeight = floorHeight
        this.panelLength = panelLength

        if (tunnelWidth < 1.0 or tunnelHeight < 1.0 or panelLength < 0.5):
            raise ValueError("Tunnel width and height must be at least 1 meter, and panel length at least 0.5 meters.")
        if (gangwayLength < 0.5):
            raise ValueError("Gangway length must be at least 0.5 meters.")

        this.extension = extension
        this.pitchAngle = 0.0
        this.gangway = None
        this.innerTunnelSlider = None

        ##### Create and assign the jetway materials
        this.materials = JetwayMaterials()

        ##### Create the rotunda and bogie
        this.rotundaPivot = None
        this.bogie = None
        this.canopyPivot = None
        this.ladder = None
        this.rotundaRadius = this.tunnelWidth / 2 + 0.8
        this.wheelRadius = 0.6
        this.chassisHeight = 0.35
        this.columnStart = this.wheelRadius * 2 + this.chassisHeight
        this.minimumSupportHeight = this.columnStart + 0.385
        if (floorHeight < this.minimumSupportHeight):
            raise ValueError("Floor height is too low to fit the bogie.")
        this.wheelWidth = 0.4
        
        ###### Create reusable mesh (call from the MeshGenerator class for the cubd creation)
        this.cubeMesh = MeshGenerator.CreateCubeMesh(f"{name}_SharedCube")
        this.cubeMesh.materials.append(this.materials.metal.GetMaterials())

        ####### Create reusable cuylinder mesh call from MeshGenerator
        this.cylinderMesh = MeshGenerator.CreateCylinderMesh(f"{name}_SharedCylinder")
        this.cylinderMesh.materials.append(this.materials.metal.GetMaterials())

        ##### the collection of objects
        this.collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(this.collection)

        #### The plain axes
        this.rootObject = this.CreateEmpty(f"{name}_Root", location=location)

    ##### Creating empty objects, this is the plain axes, and can be use as parent
    def CreateEmpty(this, name, parent=None, location=(0, 0, 0)):
        obj = bpy.data.objects.new(name, None)
        this.collection.objects.link(obj)
        obj.parent = parent
        obj.location = location

        obj.empty_display_type = "PLAIN_AXES"
        obj.empty_display_size=0.4
        return obj

    ##### This function create the box
    def CreateBox(this, name, parent, location, dimensions, material):
        obj = bpy.data.objects.new(name, this.cubeMesh)
        this.collection.objects.link(obj)

        obj.parent = parent
        obj.location = location
        obj.scale = dimensions

        obj.material_slots[0].link = "OBJECT"
        obj.material_slots[0].material = material.GetMaterials()

        return obj
    
    ###### Create a cylinder using shared mesh
    def CreateCylinder(this, name, parent, location,
                    radius, height, material):

        obj = bpy.data.objects.new(name, this.cylinderMesh)
        this.collection.objects.link(obj)
        obj.parent = parent
        obj.location = location

        diameter = radius * 2
        obj.scale = (diameter, diameter, height)

        obj.material_slots[0].link = "OBJECT"
        obj.material_slots[0].material = material.GetMaterials()

        return obj
    
    ######### This function create entire jetway
    def CreateJetway(this, jetwayOut=None):
        this.CreateGangWay()
        pitchPivot = this.CreateJetbridge(jetwayOut)
        this.CreateRotunda()
        this.CreateBogie()
        this.CreateCanopy()
        this.CreateLadder()
        return pitchPivot

    ####### Gangway has fixed size, width and height
    #### This is the part that connect with the terminal
    def CreateGangWay(this):
        if (this.gangway is not None):
            return this.gangway

        this.gangway = this.CreateEmpty("Terminal_connector", this.rootObject, (0,0, this.floorHeight))
        this.CreateTunnelSection("Gangway", this.gangway, this.gangwayLength, this.tunnelWidth, 0, this.tunnelHeight)

        #### Mark the end of the fixed gangway where it meets the moving bridge.
        frameDepth = 0.18
        frameX = this.gangwayLength - frameDepth / 2
        frameHeight = this.tunnelHeight / 2
        shell = this.materials.roofAndFloow
        for side in (-1, 1):
            frameY = side * (this.tunnelWidth / 2 - 0.07)
            this.CreateBox("Gangway_End_Post", this.gangway, (frameX, frameY, frameHeight),
                           (frameDepth, 0.14, this.tunnelHeight), shell)
        this.CreateBox("Gangway_End_Header", this.gangway, (frameX, 0, this.tunnelHeight - 0.07),
                       (frameDepth, this.tunnelWidth, 0.14), shell)

        return this.gangway

    def CreateJetbridge(this, extension=None):
        if (extension is None):
            extension = this.extension

        if (this.innerTunnelSlider is None):
            this.bridgeSectionLength = 12.0
            this.bridgeYawPivot = this.CreateEmpty(
                "Bridge_Yaw_Pivot", this.rootObject, (this.gangwayLength, 0, this.floorHeight)
            )

            this.tunnelPitchPivot = this.CreateEmpty("Tunnel_pitchPivot", this.bridgeYawPivot)
            this.outerTunnel = this.CreateEmpty("Outer_tunnel", this.tunnelPitchPivot)
            this.CreateTunnelSection("Outer", this.outerTunnel, this.bridgeSectionLength, this.tunnelWidth, 0, this.tunnelHeight)
            this.innerTunnelSlider = this.CreateEmpty("InnerTunnelSlider", this.outerTunnel)
            this.innerTunnelGeometry = this.CreateEmpty("Inner_Tunnel_Geometry", this.innerTunnelSlider)
            this.innerTunnelLength = 0.0

        this.SetExtension(extension)
        return this.tunnelPitchPivot

    ###### This function use for adjusting length of the jetbridge
    def SetExtension(this, extension):
        this.extension = max(0.0, extension)
        if (this.innerTunnelSlider is not None):
            #### Keep two meters inside the outer tunnel and add any extra reach at the aircraft end.
            slide = min(this.extension, this.bridgeSectionLength - 2.0)
            extraLength = this.extension - slide
            this.innerTunnelSlider.location.x = slide
            this.BuildInnerTunnel(this.bridgeSectionLength + extraLength)
            if (this.canopyPivot is not None):
                this.dockingCabin.location.x = this.innerTunnelLength
            this.rootObject["Extension"] = this.extension
            this.SetPitchAngle(this.pitchAngle)

    def BuildInnerTunnel(this, length): ####This function build the jetway (the one connected to airplane)
        if (length == this.innerTunnelLength):
            return
        
        for obj in this.innerTunnelGeometry.children_recursive:
            bpy.data.objects.remove(obj, do_unlink=True)

        clearance = 0.22
        innerWidth = this.tunnelWidth - clearance * 2
        innerRoof = this.tunnelHeight - clearance
        this.CreateTunnelSection("Inner", this.innerTunnelGeometry, length, innerWidth, clearance, innerRoof)
        this.innerTunnelLength = length

    ###### Jetway can have pitching angle from low to high
    def SetPitchAngle(this, angle):
        this.pitchAngle = angle
        if (this.innerTunnelSlider is None):
            return

        #### Limit downward pitch so the supports still fit above the chassis.
        supportDistance = this.bridgeSectionLength + this.extension * 0.55
        maxDrop = (this.floorHeight - this.minimumSupportHeight) / supportDistance
        minAngle = -math.degrees(math.asin(min(1.0, maxDrop)))
        angle = max(-10, minAngle, min(angle, 15))
        this.tunnelPitchPivot.rotation_euler.y = math.radians(-angle)
        this.UpdateSupports()
        if (this.ladder is not None):
            this.CreateLadder()

    ##### this function will update height, of the bogie and rotunda when the jetway elevated
    def UpdateSupports(this):
        rotation = this.tunnelPitchPivot.rotation_euler.to_matrix()

        if (this.rotundaPivot is not None):
            contact = rotation @ Vector((this.bridgeSectionLength, 0, -0.21))
            height = this.floorHeight + contact.z
            this.rotundaBase.location.x = contact.x
            this.rotundaColumn.scale.z = height - 0.15
            this.rotundaColumn.location.z = this.rotundaColumn.scale.z / 2
            this.rotundaTop.location.z = height - this.rotundaTop.scale.z / 2

        if (this.bogie is not None):
            distance = this.bridgeSectionLength + this.extension * 0.55
            floorUnderside = 0.06
            if (this.extension == 0):
                floorUnderside = -0.16

            beamCenter = rotation @ Vector((distance, 0, floorUnderside - 0.125))
            beamHeight = this.floorHeight + beamCenter.z
            this.bogie.location.x = beamCenter.x
            this.supportBeam.location.z = beamHeight
            this.supportBeam.rotation_euler.y = this.tunnelPitchPivot.rotation_euler.y

            columnHeight = beamHeight - this.columnStart
            for piston in this.hydraulicPistons:
                piston.scale.z = columnHeight
                piston.location.z = this.columnStart + columnHeight / 2
            
            for cylinder in this.hydraulicCylinders:
                cylinder.scale.z = min(1.2, columnHeight)
                cylinder.location.z = this.columnStart + cylinder.scale.z / 2

    ########## This function create the structure of the tunnel
    def CreateTunnelSection(this, name, parent, length, width, floor, roof):
        ##### Create groups for glass and empty frames
        glassPanels = this.CreateEmpty(f"{name}_glassPanels", parent) 
        metalFrames = this.CreateEmpty(f"{name}_metalFrames", parent)

        ###### materials
        metal = this.materials.metal
        glass = this.materials.glass
        roofMat = this.materials.roofAndFloow
        floorMat = this.materials.floor

        ##### Creating the roof and the floor
        locRoof = (length / 2, 0, roof)
        dimRoof = (length, width, 0.14)
        this.CreateBox(f"{name}_roof", parent, locRoof, dimRoof, roofMat)

        locFloor = (length / 2, 0, floor - 0.08)
        dimFloor = (length, width, 0.16)
        this.CreateBox(f"{name}_floor", parent, locFloor, dimFloor, floorMat)
        
        #### calculate the panel dimensions
        panelCount = math.ceil(length / this.panelLength)
        panelWidth = length / panelCount
        glassWidth = panelWidth - 0.12
        glassHeight = roof - floor - 0.22
        centerHeight = floor + 0.11 + glassHeight / 2

        #### Creating both sides (equal length, width and height)... this might be a better idea to create one time
        #### instead of creating two times... so I decided to ask chatbot to fix this for me
        for side in[-1, 1]:
            frameY = side * (width/2 - 0.055)
            glassY = side * (width/2 - 0.13)

            #### Creating the metal rail (for both bottom and top)
            this.CreateBox(f"{name}_BottomRail", metalFrames, (length / 2, frameY, floor + 0.06), (length, 0.11, 0.12), metal)
            this.CreateBox(f"{name}_TopRail", metalFrames, (length / 2, frameY, roof - 0.10), (length, 0.11, 0.12), metal)

            #### creating the metal posts
            for i in range(panelCount + 1):
                x = i * panelWidth
                x = max(0.05, min(x, length - 0.05))
                this.CreateBox(f"{name}_posts", metalFrames, (x, frameY, centerHeight), (0.10, 0.11, glassHeight), metal)

            ##### The glass panels
            for i in range(panelCount):
                x = (i + 0.5) * panelWidth
                this.CreateBox(f"{name}_glass", glassPanels, (x, glassY, centerHeight), (glassWidth, 0.04, glassHeight), glass)
                this.CreateBar(name, metalFrames, (x, frameY, centerHeight), glassWidth, glassHeight)

    ##### This one is the metal jetway bar
    def CreateBar(this, name, parent, location, width, height):
        barLength = math.sqrt(width**2 + height**2) ##### Calculate the diagonal length
        angle = math.atan2(height, width)
        bar1 = this.CreateBox(f"{name}_bar1", parent, location, (barLength, 0.045, 0.075), this.materials.metal)
        bar1.rotation_euler.y = angle

        bar2 = this.CreateBox(f"{name}_bar2", parent, location, (barLength, 0.045, 0.075), this.materials.metal)
        bar2.rotation_euler.y = -angle

    ###### for this one, I will create the wheel bogie with elevation system
    def CreateBogie(this):
        if (this.bogie is not None):
            return this.bogie

        metal = this.materials.metal
        chrome = this.materials.chrome
        yellow = this.materials.yellow
        rubber = this.materials.rubber
        wheelRadius = this.wheelRadius
        wheelWidth = this.wheelWidth

        #### Place the bogie under the exposed part of the inner tunnel.
        this.CreateJetbridge()
        distance = this.bridgeSectionLength + this.extension * 0.55
        this.bogie = this.CreateEmpty("Hydraulic_Support_Rig", this.bridgeYawPivot, (distance, 0, -this.floorHeight))
        this.wheelBogie = this.CreateEmpty("Wheel_Bogie", this.bogie)

        chassisLength = 1.8
        chassisWidth = this.tunnelWidth + 0.6
        chassisHeight = this.chassisHeight
        chassisZ = wheelRadius * 2 + chassisHeight / 2

        #### Creating the chasis
        this.CreateBox("BogieChasis", this.wheelBogie, (0,0, chassisZ), (chassisLength, chassisWidth, chassisHeight), yellow)

        ###### Create wheels on two sides
        for side in [-1, 1]:
            wheelY = side * chassisWidth / 2
            wheelLocation = (0, wheelY, wheelRadius)
            wheel = this.CreateCylinder("Bogie_Wheel", this.wheelBogie, wheelLocation, wheelRadius, wheelWidth, rubber)

            ###### Rotate cylinder to become a wheel
            wheel.rotation_euler.x = math.radians(90)

            hub = this.CreateCylinder("Wheel_Hub", this.wheelBogie, wheelLocation, wheelRadius * 0.45, wheelWidth + 0.06, chrome)
            hub.rotation_euler.x = math.radians(90)

        ###### Create lifting system
        this.liftingColumn = this.CreateEmpty(
            "Lifting_Column",
            this.bogie
        )

        ###### Height of the lifting system
        beamHeight = this.floorHeight + 0.06 - 0.125
        columnHeight = beamHeight - this.columnStart

        ###### Store hydraulic pistons for pitch adjustment
        this.hydraulicPistons = []
        this.hydraulicCylinders = []

        ###### Create twon lifting col
        for side in [-1, 1]:
            columnY = side * (this.tunnelWidth / 2 - 0.2)

            ###### Outer hydraulic cylinder
            cylinder = this.CreateCylinder(
                "HydraulicCylinder", this.liftingColumn, (0, columnY, this.columnStart + 0.6),0.22,
                1.2, metal
            )
            this.hydraulicCylinders.append(cylinder)

            ###### Chrome piston
            piston = this.CreateCylinder("Hydraulic_Piston", this.liftingColumn, (0, columnY,
                this.columnStart + columnHeight / 2), 0.14, columnHeight, chrome
            )

            this.hydraulicPistons.append(piston)

        ###### Crossbeam supporting the tunnel
        this.supportBeam = this.CreateBox("BogieSupport", this.liftingColumn,
            (0, 0, beamHeight), (0.65, this.tunnelWidth + 0.3, 0.25), metal
        )

        this.UpdateSupports()
        return this.bogie

    #### This function create rotunda, the connector between gangway and jetway
    def CreateRotunda(this):
        if (this.rotundaPivot is not None):
            return this.rotundaPivot

        radius = this.rotundaRadius
        height = this.tunnelHeight
        floorHeight = this.floorHeight
        metal = this.materials.metal
        shell = this.materials.roofAndFloow

        ##### Place the rotunda at the outer tunnel exit.
        this.CreateJetbridge()
        this.rotundaPivot = this.CreateEmpty("Rotunda_Pivot", this.outerTunnel, (this.bridgeSectionLength, 0, 0))
        rotundaBase = this.CreateEmpty("Rotunda_Base", this.bridgeYawPivot, (this.bridgeSectionLength, 0, -floorHeight))
        this.rotundaBase = rotundaBase
        this.CreateCylinder("RotundaF", rotundaBase, (0, 0, 0.15), 0.95, 0.5, shell)
        this.rotundaColumn = this.CreateCylinder("RotundaCol", rotundaBase, (0,0, floorHeight/2), 0.55, floorHeight, metal)
        this.rotundaTop = this.CreateCylinder("Rotunda_Upper", rotundaBase, (0,0, floorHeight - 0.35), 0.85, 0.5, shell)
        this.CreateCylinder("RotundaFloor", this.rotundaPivot, (0, 0, -0.11), radius, 0.2, this.materials.floor)
        this.CreateCylinder("Rotunda_Roof", this.rotundaPivot, (0, 0, height), radius, 0.18, shell)

        openingAngle = math.degrees(math.asin(this.tunnelWidth / (2 * radius)))
        wallAngles = [
            [openingAngle, 180 - openingAngle],
            [180 + openingAngle, 360 - openingAngle]
        ]

        for i in range(2):
            #### Create the rotunda wall mesh
            startAngle, endAngle = wallAngles[i]
            wallMesh = MeshGenerator.CreateCurvedWallMesh(f"RotundaWallMesh_{i}", radius, height, startAngle, endAngle)
            wall = bpy.data.objects.new(f"RotundaWall_{i}", wallMesh)

            this.collection.objects.link(wall)
            wall.parent = this.rotundaPivot
            shell.Assign(wall)

            ### add solidify to the wall
            modifier = wall.modifiers.new(name="wallThickness", type="SOLIDIFY")
            modifier.thickness = 0.08

        this.UpdateSupports()
        return this.rotundaPivot

    def CreateCanopyMesh(this, name, parent, width, height, depth, rings, material, thickness):
        #### Each ring goes up one side, across the roof, and down the other side.
        profile = [(-1, -1, 0.25), (-1, -0.65, 0.34), (-1, -0.30, 0.23), (-1, 0, 0),
                   (1, 0, 0), (1, -0.30, 0.23), (1, -0.65, 0.34), (1, -1, 0.25)]
        vertices = []
        faces = []

        for distance, fold in rings:
            halfWidth = width / 2 + 0.12 * distance + fold
            for side, level, setback in profile:
                x = distance * (depth - setback)
                y = side * halfWidth
                z = height * level + (1 + level) * (0.12 * distance + fold)
                vertices.append((x, y, z))

        pointsPerRing = len(profile)
        for ring in range(len(rings) - 1):
            for point in range(pointsPerRing - 1):
                index = ring * pointsPerRing + point
                faces.append((index, index + 1, index + 1 + pointsPerRing, index + pointsPerRing))

        mesh = MeshGenerator.CreateMesh(f"{name}_Mesh", vertices, faces)
        obj = bpy.data.objects.new(name, mesh)
        this.collection.objects.link(obj)
        obj.parent = parent
        material.Assign(obj)
        solidify = obj.modifiers.new(name="Canopy Thickness", type="SOLIDIFY")
        solidify.thickness = thickness
        solidify.offset = 0

    def CreateCanopy(this):
        if (this.canopyPivot is not None):
            return this.canopyPivot

        this.CreateJetbridge()
        height = this.tunnelHeight - 0.44
        width = this.tunnelWidth - 0.44
        depth = 2.0
        cabinLength = 2.1
        cabinWidth = width + 0.30
        cabinFloor = 0.22
        cabinRoof = cabinFloor + height
        fabric = this.materials.canopy
        shell = this.materials.roofAndFloow
        metal = this.materials.metal

        #### The cabin moves with the inner tunnel. The hood hinges at its front.
        this.dockingCabin = this.CreateEmpty("Docking_Cabin", this.innerTunnelSlider,
                                            (this.innerTunnelLength, 0, 0))
        cabin = this.dockingCabin
        this.CreateBox("Cabin_Floor", cabin, (cabinLength / 2, 0, cabinFloor - 0.08),
                       (cabinLength, cabinWidth, 0.16), this.materials.floor)
        this.CreateBox("Cabin_Roof", cabin, (cabinLength / 2, 0, cabinRoof + 0.08),
                       (cabinLength, cabinWidth, 0.16), shell)

        for side in (-1, 1):
            y = side * (cabinWidth / 2 - 0.05)
            for x in (0.06, 1.04, cabinLength - 0.06):
                this.CreateBox("Cabin_Post", cabin, (x, y, cabinFloor + height / 2), (0.12, 0.10, height), metal)

            #### The aft opening on the stair side is the service entrance.
            wallStart = 1.04
            if (side == -1):
                wallStart = 0.0
            wallLength = cabinLength - wallStart
            wallX = wallStart + wallLength / 2
            windowHeight = height * 0.94
            this.CreateBox("Cabin_Window", cabin, (wallX, y, cabinFloor + windowHeight / 2),
                           (wallLength, 0.06, windowHeight), this.materials.glass)
            this.CreateBox("Cabin_Window_Header", cabin, (cabinLength / 2, y, cabinRoof - height * 0.03),
                           (cabinLength, 0.10, height * 0.06), metal)

        ##### The AC unit
        this.CreateBox("Cabin_AC_Unit", cabin, (-0.55, 0, -0.25), (1.10, 1.10, 0.62), shell)

        #### This is the canopy pivot point
        this.canopyPivot = this.CreateEmpty("Canopy_Pivot", cabin, (cabinLength, 0, cabinRoof))
        canopy = this.CreateEmpty("Flexible_Canopy", this.canopyPivot)
        rings = [(0.0, 0.0)]

        for index in range(1, 18):
            fold = 0.0
            if (index % 2 == 1):
                fold = 0.065
            rings.append((index * 0.93 / 18, fold))

        rings.append((0.93, 0.0))
        this.CreateCanopyMesh("Canopy_Bellows", canopy, width, height, depth, rings, fabric, 0.045)

        rim = [(0.91, 0.025), (1.0, 0.025)]
        this.CreateCanopyMesh("FrontCanopy", canopy, width, height, depth, rim,
                              this.materials.roofAndFloow, 0.10)
        thresholdDepth = depth - 0.25
        this.CreateBox("Canopy_Threshold", canopy, (thresholdDepth / 2, 0, -height - 0.05),
                       (thresholdDepth, width + 0.24, 0.10), this.materials.metal)
        this.dockingPoint = this.CreateEmpty("Docking_Point", canopy, (thresholdDepth, 0, -height))
        return this.canopyPivot

    def SetCanopyAngle(this, angle):
        canopyPivot = this.CreateCanopy()
        canopyPivot.rotation_euler.y = math.radians(max(0, min(angle, 35)))

    def CreateLadder(this):
        if (this.innerTunnelSlider is None):
            this.CreateJetbridge()
            
        width = 0.9
        tipX = this.innerTunnelSlider.location.x + this.innerTunnelLength
        sideY = (this.tunnelWidth - 0.44) / 2
        landingX = tipX - 0.65
        
        if (this.canopyPivot is not None):
            landingX = tipX + 1.0
            sideY = sideY + 0.15
        rotation = this.tunnelPitchPivot.rotation_euler.to_matrix()
        landing = rotation @ Vector((landingX, sideY, 0.22))
        height = this.floorHeight + landing.z

        if (this.ladder is None):
            this.ladder = this.CreateEmpty("Service_Ladder", this.bridgeYawPivot)
        this.ladder.location = (landing.x, landing.y + width / 2, -this.floorHeight)
        this.ladder.rotation_euler.z = math.radians(90)

        if (this.ladder.get("Height") == height):
            return this.ladder
        
        for obj in this.ladder.children:
            bpy.data.objects.remove(obj, do_unlink=True)
        this.ladder["Height"] = height

        metal = this.materials.metal
        landingDepth = 0.85
        stepCount = max(1, math.ceil(height / 0.20))
        rise = height / stepCount
        run = 0.25
        stairRun = stepCount * run
        this.CreateBox("Ladder_Landing", this.ladder, (0, landingDepth / 2, height - 0.05),
                       (width, landingDepth, 0.10), metal)

        for index in range(1, stepCount + 1):
            y = landingDepth + (index - 0.5) * run
            z = height - index * rise
            this.CreateBox("Ladder_Tread", this.ladder, (0, y, z + 0.04), (width, 0.25, 0.08), metal)

        railLength = math.hypot(stairRun, height)
        railAngle = -math.atan2(height, stairRun)
        for side in (-1, 1):
            x = side * width / 2
            y = landingDepth + stairRun / 2
            stringer = this.CreateBox("Ladder_Stringer", this.ladder, (x, y, height / 2),
                                      (0.08, railLength, 0.12), metal)
            handrail = this.CreateBox("Ladder_Handrail", this.ladder, (x, y, height / 2 + 0.95),
                                      (0.05, railLength, 0.05), metal)
            stringer.rotation_euler.x = railAngle
            handrail.rotation_euler.x = railAngle
            for fraction in (0, 0.5, 1):
                postY = landingDepth + stairRun * fraction
                postZ = height * (1 - fraction) + 0.475
                this.CreateBox("Ladder_Rail_Post", this.ladder, (x, postY, postZ), (0.05, 0.05, 0.95), metal)

        return this.ladder
    
