import bpy

####### This is the base class of the material
class MatConfigure:
    def __init__(this, name, color=(1,1,1), alpha=1.0):
        ########### This one I will create the simple material, and enable the node using attr
        this.name = name
        this.color = color 
        this.alpha = max(0.0, min(1.0, alpha))
        this.material = bpy.data.materials.new(name=name)
        this.material.use_nodes = True

        ##### in this one I allow to use shader nodes, then connect them via linking...
        #### This is just the attributes
        this.nodes = this.material.node_tree.nodes
        this.links = this.material.node_tree.links
        this.nodes.clear()

        ####### This one is for the output node
        this.output = this.nodes.new("ShaderNodeOutputMaterial") ### This one is the final dest of the node --> output node
        this.output.location = [500, 0] #### just a location that it will appear in the shader editor

        ###### create the initial shader state and alpha
        this.shader = None
        this.alphaMix = None
        red, green, blue = this.color
        this.material.diffuse_color = (red, green, blue, this.alpha)

    ###### Creating the shader node and connecting to the material output
    def CreateShader(this, shaderType: str, shaderName=None):
        this.shader = this.nodes.new(shaderType)
        if (shaderName is not None):
            this.shader.name = shaderName
        this.alphaMix = None
        this.shader.location = [0,0]
        this.links.new(this.shader.outputs[0], this.output.inputs["Surface"])

        this.SetColor(this.color)
        this.SetAlpha(this.alpha)

    ##### Simply change the color of the material
    def SetColor(this, color:str):
        this.color = color
        red, green, blue = color
        this.material.diffuse_color = (red, green, blue, this.alpha)

        if (this.shader is None):
            return
        mat = this.material
        shaderName = this.shader.name
        rgba = (red, green, blue, 1.0)
        if ("Base Color" in this.shader.inputs):
            mat.node_tree.nodes[shaderName].inputs["Base Color"].default_value = rgba
        elif ("Color" in this.shader.inputs):
            mat.node_tree.nodes[shaderName].inputs["Color"].default_value = rgba

    def SetAlpha(this, alpha:float):
        this.alpha = max(0.0, min(1.0, alpha))
        red, green, blue = this.color
        this.material.diffuse_color = (red, green, blue, this.alpha)

        if (this.shader is None):
            return
        if ("Alpha" in this.shader.inputs):
            this.shader.inputs["Alpha"].default_value = this.alpha
        else:
            if (this.alphaMix is None and this.alpha < 1.0):
                transparent = this.nodes.new("ShaderNodeBsdfTransparent")
                transparent.location = (0, -250)
                this.alphaMix = this.nodes.new("ShaderNodeMixShader")
                this.alphaMix.location = (250, 0)

                this.links.new(transparent.outputs[0], this.alphaMix.inputs[1])
                this.links.new(this.shader.outputs[0], this.alphaMix.inputs[2])
                this.links.new(this.alphaMix.outputs[0], this.output.inputs["Surface"])

            if (this.alphaMix is not None):
                this.alphaMix.inputs[0].default_value = this.alpha

    #### FOr this one, you can change the proprtty by the name
    ### example: mat.CreateProperty("Metallic", 0.2)
    def CreateProperty(this, propertyName: str, value):
        if (this.shader and propertyName in this.shader.inputs):
            this.shader.inputs[propertyName].default_value = value
        else:
            print(f"Seems like the property {propertyName} not exist")

    def Assign(this, obj, replace=True):
        if (obj is None or not hasattr(obj.data, "materials")):
            print(f"Object: {obj} has no material")
            return
        if (replace):
            obj.data.materials.clear()
        if (this.material.name not in obj.data.materials):
            obj.data.materials.append(this.material)

    def AssignMultiple(this, objects, replace=True):
        for obj in objects:
            this.Assign(obj, replace)

    ##### This one returns the material data block
    def GetMaterials(this):
        return this.material

######## Principle bsdf material, it is being inherited from the base material class
### Other materials also inherited from this one
class PrincipledMaterial(MatConfigure):
    def __init__(this, name, color=(1, 1, 1), alpha=1, metallic=0.0, roughness=0.5, transmission=0.0, ior=1.0, coat=0.0):
        super().__init__(name, color, alpha)
        this.CreateShader("ShaderNodeBsdfPrincipled", "Principled BSDF")
        mat = this.material
        mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metallic
        mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = roughness
        mat.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = ior
        mat.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = transmission
        mat.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = coat

class GlassMaterial(MatConfigure):
    def __init__(this, name, color=(1, 1, 1), alpha=1.0, roughness=0.0, ior=1.45):
        super().__init__(name, color, alpha)
        this.CreateShader("ShaderNodeBsdfGlass", "Glass BSDF")
        mat = this.material
        mat.node_tree.nodes["Glass BSDF"].inputs["Roughness"].default_value = roughness
        mat.node_tree.nodes["Glass BSDF"].inputs["IOR"].default_value = ior

class TranslucentMaterial(MatConfigure):
    def __init__(this, name, color=(1, 1, 1), alpha=1.0):
        super().__init__(name, color, alpha)
        this.CreateShader("ShaderNodeBsdfTranslucent", "Translucent BSDF")

class Emission(MatConfigure):
    def __init__(this, name, color=(1, 1, 1), alpha=1.0, strength=1.0):
        super().__init__(name, color, alpha)
        this.CreateShader("ShaderNodeEmission", "Emission")
        mat = this.material
        mat.node_tree.nodes["Emission"].inputs["Strength"].default_value = strength

class GlossyMaterial(MatConfigure):
    def __init__(this, name, color=(1, 1, 1), alpha=1.0, roughness=0.2):
        super().__init__(name, color, alpha)
        this.CreateShader("ShaderNodeBsdfAnisotropic", "Glossy BSDF")
        mat = this.material
        mat.node_tree.nodes["Glossy BSDF"].inputs["Roughness"].default_value = roughness

class TransparentMaterial(MatConfigure):
    def __init__(this, name, color=(1, 1, 1), alpha=1.0):
        super().__init__(name, color, alpha)
        this.CreateShader("ShaderNodeBsdfTransparent", "Transparent BSDF")

##### This one is the implementation of BSDF material output... 
##### Implementing toon shader (mostly look like anime style)
class ToonMaterial(MatConfigure):
    def __init__(this, name, color=(1, 1, 1), alpha=1.0, shadowColor=None):
        super().__init__(name, color, alpha)
        this.shadowColor = shadowColor
        
        diffuse = this.nodes.new("ShaderNodeBsdfDiffuse")
        diffuse.location = (-700, 0)
        diffuse.inputs["Color"].default_value = (1, 1, 1, 1)

        lightColor = this.nodes.new("ShaderNodeShaderToRGB")
        lightColor.location = (-480, 0)
        this.links.new(diffuse.outputs["BSDF"], lightColor.inputs["Shader"])

        ramp = this.nodes.new("ShaderNodeValToRGB")
        ramp.label = "Shadow, Midtone, Light"
        ramp.location = (-260, 0)

        ##### This will create the color ramp
        this.ramp = ramp.color_ramp
        this.ramp.interpolation = "CONSTANT"
        this.ramp.elements[1].position = 0.60
        this.ramp.elements.new(0.30)
        this.links.new(lightColor.outputs["Color"], ramp.inputs["Fac"])

        this.CreateShader("ShaderNodeEmission", "Toon Color")
        this.links.new(ramp.outputs["Color"], this.shader.inputs["Color"])

    def SetColor(this, color):
        super().SetColor(color)

        red, green, blue = color

        #### The element[0] is the shadow, element[1] is the midtone and element[2] is the shade
        #### This create the toon shading
        this.ramp.elements[0].color = (red * 0.28, green * 0.28, blue * 0.28, 1.0)
        this.ramp.elements[1].color = (red * 0.65, green * 0.65, blue * 0.65, 1.0)
        this.ramp.elements[2].color = (red, green, blue, 1.0)
        
        if (this.shadowColor is not None):
            shadowRed, shadowGreen, shadowBlue = this.shadowColor
            this.ramp.elements[0].color = (shadowRed, shadowGreen, shadowBlue, 1.0)
            this.ramp.elements[1].color = ((red + shadowRed) / 2, (green + shadowGreen) / 2, (blue + shadowBlue) / 2, 1.0)
