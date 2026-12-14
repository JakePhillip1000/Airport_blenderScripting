import bpy
import bmesh # pyright: ignore[reportMissingModuleSource] 
import math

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
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segments,
            radius1=radius, radius2=radius, depth=height
        )
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()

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
