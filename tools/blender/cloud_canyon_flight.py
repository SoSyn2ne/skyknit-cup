"""The canyon's ten-second right-bank, glide and lift performance (+Y forward)."""

import math

from mathutils import Vector

from cloud_canyon_wings import animate_wing_flex, prepare_wing_flex


def ease(start, end, time):
    t = min(1.,max(0.,(time-start)/(end-start)))
    return t*t*(3-2*t)


def bank(time):
    return ease(2.00,3.85,time)-ease(4.92,6.54,time)


def position(time):
    progress = time/10
    bend = 2.55*ease(2.55,5.55,time)-2.25*ease(6.35,9.50,time)
    x = -4+13*ease(0,10,time)+1.10*math.sin(math.tau*progress)+bend
    y = -8+86*progress
    z = 18+3*math.sin(math.pi*.86*progress)
    z -= 1.26*(ease(5.55,7.24,time)-ease(7.34,8.90,time))
    return Vector((x,y,z))


def pose(rig, rotation, frame):
    rig.rotation_euler = rotation
    rig.keyframe_insert(data_path="rotation_euler",frame=frame)


def animate_flight(objects, camera, rotor, frames, fps):
    root = objects["DragonRoot"]
    flex = prepare_wing_flex(objects)
    for frame in range(frames+1):
        seconds = frame/fps
        t = frame/frames
        phase = math.tau*(.69*seconds+.035*math.sin(.91*seconds)-.12)
        drive = (.97*(1-ease(2.15,3.75,seconds)+ease(6.55,7.45,seconds))
                 -.61*ease(8.95,10.,seconds))
        lean = bank(seconds)
        route = position(seconds)
        tangent = position(seconds+.07)-position(seconds-.07)
        roll = .43*lean-.075*(ease(5.85,6.65,seconds)-ease(6.82,7.73,seconds))
        yaw = -math.atan2(tangent.x,tangent.y)
        pitch = .98*math.atan2(tangent.z,tangent.y)+.022-.047*drive*math.cos(phase-.25)
        lift = -.255*drive*math.cos(phase-.55)

        # The body responds just after the roots push down. The camera follows
        # the unflapped route, leaving the breathing room above the shoulders.
        root.location = route + Vector((0,0,lift))
        root.keyframe_insert(data_path="location",frame=frame)
        pose(root,(pitch,roll,yaw),frame)
        pose(objects["HeadRig"],(-.48*pitch+.018*drive*math.cos(phase-.7),
                                 -.57*roll,-.18*bank(seconds+.27)+.09*bank(seconds-.72)),frame)

        for side,sign in (("L",-1),("R",1)):
            local_phase = phase+sign*.15*bank(seconds+.27)
            stroke = -math.cos(local_phase+.22*math.sin(local_phase*.5)**2)
            # Arms lead the turn. In the glide the inside shoulder trims down
            # while the outside sails high; the hand and web retain tension.
            shoulder = .018+.68*drive*stroke+sign*.125*bank(seconds+.36)
            sweep = .047-.15*drive*math.cos(local_phase-.46)-.042*lean
            pose(objects["WingRig_"+side],(-.042*drive*math.sin(local_phase),
                                           sign*shoulder,sign*sweep),frame)
            trail = .06*drive*math.cos(phase-.80+sign*.10)
            pose(objects["LegRig_Fore_"+side],(-1.34+.13*drive+trail,sign*.13,sign*.044),frame)
            pose(objects["LegRig_Hind_"+side],(-1.12+.11*drive+.75*trail,sign*.105,sign*.028),frame)
        animate_wing_flex(flex,frame,phase,drive)

        # Each joint inherits the last one. Small contributions with a phase
        # lag accumulate into a single sweep along the taper of the whole tail.
        for i in range(1,6):
            delayed = phase-.53*i
            sweep = (.032+.006*i)*math.sin(1.73*seconds-.49*i)
            sweep += .044*bank(seconds-.12*i)+.022*drive*math.cos(delayed)
            heave = .025*drive*math.sin(delayed)-.15*pitch
            pose(objects[f"TailRig_{i}"],(heave,-.026*lean,sweep),frame)

        pose(rotor,(0,.36*seconds,0),frame)
        # Leave the horizon level and the ring ahead. A slight positional lag
        # lets the dragon enter the bank in frame without rolling the viewer.
        follow = position(max(0,seconds-.19))
        smooth_z = 18+3*math.sin(math.pi*.86*t)
        height = .22*smooth_z+.78*follow.z
        camera.location = (follow.x-.34+1.05*ease(0,10,seconds)+.84*lean,route.y-14.40,
                           height+5.48+.25*math.sin(t*math.pi))
        look = Vector((route.x+2.55-5.75*ease(0,10,seconds),route.y+54,
                       height-5.05+2.8*ease(0,10,seconds)))
        camera.keyframe_insert(data_path="location",frame=frame)
        pose(camera,(look-camera.location).to_track_quat("-Z","Y").to_euler(),frame)
