from matplotlib import pyplot as plt
import numpy as np
import random
import math

DT = 0.05 
NAV_CONST = 5


def spherical_to_cartesian(r, theta1, theta2):
    x = r * np.sin(theta1) * np.cos(theta2)
    y = r * np.sin(theta1) * np.sin(theta2)
    z = r * np.cos(theta1)
    return np.array([x, y, z])

def length(vector):
    return math.sqrt(sum(x**2 for x in vector))

def calc_lateral_accel(e1: 'Entity', e2: 'Entity'):
    r = e2.position - e1.position
    v = e2.velocity - e1.velocity

    sq_length = np.dot(r, r)
    if sq_length < 1e-6:
        return np.zeros(3)

    w = np.cross(r, v) / sq_length

    e1_speed = length(e1.velocity)
    if e1_speed < 0.01:
        e1v_norm = np.array([1, 0, 0], dtype='float64')
    else:
        e1v_norm = e1.velocity / e1_speed

    a = -NAV_CONST * length(v) * np.cross(e1v_norm, w)

    return a

def calc_enemy_acceleration(e1, e2):

    r = e2.position - e1.position

    if True or length(r) > 30:
        # not detected, random movement
        sph = [random.uniform(-2.5, 2.5), *(math.radians(random.uniform(0., 360.)) for _ in range(2))]
        a = np.array(spherical_to_cartesian(*sph), dtype='float64')
        return a
    else:
        # smart dodging by turning to 90 degrees of incoming missile
        a = np.cross(e2.velocity, r)
        a /= length(a)
        a *= 4
        return a

def collision_detected(pos1: np.ndarray, pos2: np.ndarray, threshold = 5):
    r = pos2 - pos1
    d = np.linalg.norm(r)
    if d < threshold:
        return True
    return False


class Entity:

    VELOCITY_CAP: float = 20

    def __init__(self, position: np.ndarray, velocity:np.ndarray) -> None:
        self.position = position
        self.velocity = velocity
        self.acceleration = np.zeros(3)

    def __repr__(self) -> str:
        return f"{self.position} {self.velocity}"

    def tick(self):

        if x := length(self.velocity) > self.VELOCITY_CAP:
            self.velocity /= x
            self.velocity *= self.VELOCITY_CAP

        self.velocity += self.acceleration * DT
        self.position += self.velocity * DT

    def set_accel(self, target):
        # add accel cap
        if x := length(target) > 5:
            print("accel limited")
            target = target / x * 5
        self.acceleration = target


if __name__ == '__main__':
    ent1 = Entity(np.array([0.0, 0.0, 0], dtype='float64'), np.array([0, 0, 0], dtype='float64'))
    ent2 = Entity(np.array([500.0, 450.0, 0.0], dtype='f' \
    'loat64'), np.array(spherical_to_cartesian(random.uniform
    (4.5, 5.5), *[math.radians(random.uniform(0., 360.)) for _ in
    range(2)]), dtype='float64'))

    ent1.VELOCITY_CAP = 18
    ent2.VELOCITY_CAP = 10

    ent1.velocity = (10 * (ent2.position / length(ent2.position))).copy()

    ent1_pos = []
    ent2_pos = []

    t = 0

    epoch = 0

    plt.ion()
    f = plt.figure()
    ax = plt.axes(projection='3d')

    # create empty 3D lines and update them each tick for dynamic plotting
    missile_line, = ax.plot([], [], [], label='Missile')
    enemy_line, = ax.plot([], [], [], label='Enemy')

    while True:
        ent1.set_accel(calc_lateral_accel(ent1, ent2))
        if epoch % 1 == 0: ent2.set_accel(calc_enemy_acceleration(ent1, ent2))
        ent1.tick()
        ent2.tick()
        ent1_pos.append(ent1.position.copy())
        ent2_pos.append(ent2.position.copy())

        # update dynamic plot
        ep1 = np.array(ent1_pos)
        ep2 = np.array(ent2_pos)
        if ep1.shape[0] > 0:
            missile_line.set_data(ep1[:, 0], ep1[:, 1])
            missile_line.set_3d_properties(ep1[:, 2])  # type: ignore
        if ep2.shape[0] > 0:
            enemy_line.set_data(ep2[:, 0], ep2[:, 1])
            enemy_line.set_3d_properties(ep2[:, 2])  # type: ignore

        # expand axis limits dynamically to keep both traces visible
        all_pts = np.vstack((ep1, ep2))
        xmin, ymin, zmin = all_pts.min(axis=0)
        xmax, ymax, zmax = all_pts.max(axis=0)
        margin = 10
        ax.set_xlim(xmin - margin, xmax + margin)
        ax.set_ylim(ymin - margin, ymax + margin)
        ax.set_zlim(zmin - margin, zmax + margin)  # type: ignore

        plt.draw()
        plt.pause(0.0005)

        if collision_detected(ent1.position, ent2.position):
            break
        t += DT
        epoch += 1
        print(f"{ent1.position} {length(ent1.velocity):.4f}\t{ent2.position} {length(ent2.velocity):.4f}")


    print("time taken", t)
    # finalize plot
    plt.ioff()
    ax.legend()
    # set axis titles
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    # ax.set_zlabel('Z')

    plt.show()







