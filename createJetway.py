import bpy
import bmesh # pyright: ignore[reportMissingModuleSource] 
import math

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
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=height)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()

        return mesh

    @staticmethod
    def CreatePlaneMesh(name, size=1.0):
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size/2)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()

        return mesh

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
        
        #### Floor inside the jetway
        this.floor = PrincipledMaterial("Jetway_Floor", color=(0.23, 0.24, 0.25), roughness=0.85)

        #### Interior lighting
        this.light = Emission("Jetway_Light", color=(0.85, 0.93, 1.0), strength=3.0)

####### This class will include all the jetway structure and the components
class Jetway:
    def __init__(this, name="Jetway", location=(0, 0, 0), gangwayLength=1, extension=5.0,
                 tunnelWidth=3.0, tunnelHeight=2.8, floorHeight=4.5, panelLength=2.0, JetwayLength=12.0):
        this.name = name
        this.gangwayLength = gangwayLength
        this.tunnelWidth = tunnelWidth
        this.tunnelHeight = tunnelHeight
        this.floorHeight = floorHeight
        this.panelLength = panelLength

        if JetwayLength < 0.5:
            print("Jetway length too short")
        this.JetwayLength = JetwayLength

        if (tunnelWidth < 1.0 or tunnelHeight < 1.0 or panelLength < 0.5):
            print("Too low height, width and length")
        if (gangwayLength < 0.5):
            print("Ganagway is too short")

        this.extension = extension
        this.gangway = None
        this.innerTunnelSlider = None

        ##### Create and assign the jetway materials
        this.materials = JetwayMaterials()

        ##### Create the rotunda and bogie
        this.rotundaPivot = None
        this.bogie = None
        this.rotundaRadius = this.tunnelWidth / 2 + 0.35
        this.bogiePosition = this.JetwayLength * 0.8
        this.wheelRadius = 0.4
        this.wheelWidth = 0.3
        
        ###### Create reusable mesh (call from the MeshGenerator class for the cubd creation)
        this.cubeMesh = MeshGenerator.CreateCubeMesh(f"{name}_SharedCube")
        this.cubeMesh.materials.append(this.materials.metal.GetMaterials())

        ####### Create reusable cuylinder mesh call from MeshGenerator
        this.cylinderMesh = MeshGenerator.CreateCylinderMesh(f"{name}_SharedCylineder")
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
        return this.CreateJetbridge(jetwayOut)

    ####### Gangway has fixed size, width and height
    #### This is the part that connect with the terminal
    def CreateGangWay(this):
        if (this.gangway is not None):
            return this.gangway

        this.gangway = this.CreateEmpty("Terminal_connector", this.rootObject, (0,0, this.floorHeight))
        this.CreateTunnelSection("Gangway", this.gangway, this.gangwayLength, this.tunnelWidth, 0, this.tunnelHeight)

        return this.gangway

    def CreateJetbridge(this, extension=None):
        if (extension is None):
            extension = this.extension

        if (this.innerTunnelSlider is None):
            this.tunnelPitchPivot = this.CreateEmpty("Tunnel_pitchPivot", this.rootObject, (this.gangwayLength, 0, this.floorHeight))
            this.outerTunnel = this.CreateEmpty("Outer_tunnel", this.tunnelPitchPivot)
            this.CreateTunnelSection("Outer", this.outerTunnel, this.JetwayLength, this.tunnelWidth, 0, this.tunnelHeight)
            this.innerTunnelSlider = this.CreateEmpty("InnerTunnelSlider", this.outerTunnel)

            clearance = 0.22 ###### space between inner and outer tunnel
            this.CreateTunnelSection("Inner", this.innerTunnelSlider, this.JetwayLength, this.tunnelWidth - clearance * 2, clearance, this.tunnelHeight - clearance)

        this.SetExtension(extension)
        return this.tunnelPitchPivot

    ###### This function use for adjusting length of the jetbridge
    def SetExtension(this, extension):
        this.extension = max(0.0, min(extension, this.JetwayLength))
        if (this.innerTunnelSlider is not None):
            this.innerTunnelSlider.location.x = this.extension
            this.rootObject["Extension"] = this.extension

    ###### Jetway can have pitching angle from low to high
    def SetPitchAngle(this, angle):
        if (this.innerTunnelSlider is None):
            return

        angle = max(-10, min(angle, 15))
        this.tunnelPitchPivot.rotation_euler.y = math.radians(-angle)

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
                x = max(0.005, min(x, length - 0.05))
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



    #### This function create the rotunda
