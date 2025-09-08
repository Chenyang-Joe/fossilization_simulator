import random
import time
import math
import numpy as np
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector

def random_direction_old():
    longitude = random.random() * 360
    latitude = random.random() * 180 - 90


    x = math.cos(math.radians(latitude)) * math.cos(math.radians(longitude))
    y = math.cos(math.radians(latitude)) * math.sin(math.radians(longitude))
    z = math.sin(math.radians(latitude))
    direction = np.array([x, y, z])
    direction = direction / np.linalg.norm(direction)
    return direction

def random_direction():
    # This function generates a random unit vector in 3D space.
    # It uses spherical coordinates to ensure uniform distribution over the sphere.
    # Because dA = \sin\theta \, d\theta \, d\phi = dz \times d\phi, which is uniformly sampled by changing \z and \phi.
    z = 2.0 * random.random() - 1.0          # uniform in [-1, 1]
    phi = 2.0 * math.pi * random.random()    # uniform in [0, 2π)
    r = math.sqrt(1.0 - z*z)
    x = r * math.cos(phi)
    y = r * math.sin(phi)
    
    return np.array([x, y, z])               # already unit length

import numpy as np

def random_rotation_matrix():
    """
    Generate a random 3x3 rotation matrix uniformly distributed in SO(3).
    Based on sampling a random unit quaternion.
    """
    # Three random numbers in [0,1)
    u1, u2, u3 = np.random.rand(3)

    # Quaternion components
    q1 = np.sqrt(1 - u1) * np.sin(2 * np.pi * u2)
    q2 = np.sqrt(1 - u1) * np.cos(2 * np.pi * u2)
    q3 = np.sqrt(u1) * np.sin(2 * np.pi * u3)
    q4 = np.sqrt(u1) * np.cos(2 * np.pi * u3)

    # Rotation matrix from quaternion (q1,q2,q3,q4)
    R = np.array([
        [1 - 2*(q3**2 + q4**2),     2*(q2*q3 - q1*q4),     2*(q2*q4 + q1*q3)],
        [    2*(q2*q3 + q1*q4), 1 - 2*(q2**2 + q4**2),     2*(q3*q4 - q1*q2)],
        [    2*(q2*q4 - q1*q3),     2*(q3*q4 + q1*q2), 1 - 2*(q2**2 + q3**2)]
    ])
    return R




# new way

def lighten_faces(mesh, disk_radius, disk_center, projection_direction):
    # return the barycenter of the faces
    face_barycenters = mesh.triangles_center  # (num_faces, 3)

    rmi = trimesh.ray.ray_pyembree.RayMeshIntersector(mesh)  # fast (needs pyembree)


    lighten_idx = []
    dist_list = []
    for i, face_center in enumerate(face_barycenters):
        connection = face_center - disk_center
        # length of the projection of connection onto projection_direction
        distance = np.abs(np.linalg.norm(np.cross(connection, projection_direction))/np.linalg.norm(projection_direction))  # perpendicular distance
        dist_list.append(distance)
        if distance < disk_radius:
            locations, index_ray, index_tri = rmi.intersects_location(
                ray_origins=face_center.reshape(1, 3),
                ray_directions= -1 * projection_direction.reshape(1, 3),
                multiple_hits=True
            )
            projected = False
            if len(locations) == 0: 
                projected = True
            elif len(locations) == 1 and np.linalg.norm(locations - face_center) < 1e-6:
                projected = True
            if projected:          
                lighten_idx.append(i)

    print(max(dist_list), min(dist_list))
    return lighten_idx











# the old way

def generate_disk(radius = 1, grid_res = 50):
    # This function generates a disk of particles in the YZ plane.
    # It creates a grid of points within the specified radius and resolution.
    points = []
    for i in range(grid_res + 1):
        for j in range(grid_res + 1):
            y = (i / grid_res) * radius * 2 - radius
            z = (j / grid_res) * radius * 2 - radius
            if y**2 + z**2 <= radius**2:  # Check if the point is within the disk
                points.append((0.0, y, z))  # z-coordinate is zero for the disk
    return np.array(points)



def projecting_mesh_surface(mesh, starting_points, direction):
    surface_points = []

    try:
        rmi = trimesh.ray.ray_pyembree.RayMeshIntersector(mesh)  # fast (needs pyembree)
    except Exception:
        rmi = trimesh.ray.ray_triangle.RayMeshIntersector(mesh)  # pure NumPy fallback

    
    for starting_point in starting_points:
        locations, index_ray, index_tri = rmi.intersects_location(
            ray_origins=starting_point.reshape(1, 3),
            ray_directions=direction.reshape(1, 3),
            multiple_hits=True
        )

        if len(locations) != 0:
            # Pick the closest hit in the +direction
            t = ((locations - starting_point) @ direction)  # distance along the ray
            i = np.argmin(t)
            hit_point = locations[i]
            hit_face_index = index_tri[i]
            # print("Hit point:", hit_point)
            # print("Face index:", hit_face_index)
            surface_points.append(hit_point)
        # else:
        #     print("No intersection.")

    return np.array(surface_points)


def face_of_surface_point(mesh: trimesh.Trimesh, point, tol=None):
    p = np.asarray(point, dtype=float).reshape(1, 3)


    tol = 1e-7 

    # Closest point + triangle id
    closest_pts, dists, tri_ids = trimesh.proximity.closest_point(mesh, p)

    if dists[0] > tol:
        raise ValueError(
            f"Point not on surface within tolerance: dist={dists[0]:.3e}, tol={tol:.3e}"
        )

    face_idx = int(tri_ids[0])

    # # Optional: sanity check via barycentric coordinates
    # # (helps confirm the point lies in/very near that triangle)
    # tri = mesh.triangles[face_idx][None, ...]       # (1, 3, 3)
    # bary = trimesh.triangles.points_to_barycentric(tri, p)[0]  # (3,)
    # # If slightly outside due to numerics, allow small negative slop
    # if not (bary >= -1e-6).all():
    #     # Still accept: the closest triangle is fine for edge/vertex cases.
    #     # If you want to *enforce* inside-triangle, uncomment the next line:
    #     # raise ValueError("Point projects outside the chosen triangle.")
    #     pass

    return face_idx
