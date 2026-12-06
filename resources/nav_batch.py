#!/usr/bin/env python3
import os
"""Lab 08 batch navigation runner for ROS 2 Jazzy/Nav2."""
import csv, math, sys, time, rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from rclpy.parameter import Parameter
TIMEOUT = 90.0
def make_goal(nav, x, y, yaw):
    goal = PoseStamped(); goal.header.frame_id = "map"; goal.header.stamp = nav.get_clock().now().to_msg()
    goal.pose.position.x = float(x); goal.pose.position.y = float(y)
    goal.pose.orientation.z = math.sin(float(yaw) / 2.0); goal.pose.orientation.w = math.cos(float(yaw) / 2.0)
    return goal
def parse_points(args):
    points=[]
    for raw in args:
        values=[float(part) for part in raw.split(",")]
        if len(values) not in (2,3): raise ValueError("Each point must be x,y or x,y,yaw")
        points.append((values[0],values[1],values[2] if len(values)==3 else 0.0))
    return points
def main():
    if len(sys.argv)<3: print("usage: nav_batch.py OUTPUT.csv x,y[,yaw] ...",file=sys.stderr); return 2
    csv_path=sys.argv[1]; points=parse_points(sys.argv[2:])
    rclpy.init(); nav=BasicNavigator("nav_batch")
    nav.set_parameters([Parameter("use_sim_time",Parameter.Type.BOOL,True)])
    if os.environ.get("LAB08_SKIP_ACTIVE_WAIT") != "1": nav.waitUntilNav2Active(); nav.get_logger().info("Nav2 active; starting Lab08 batch")
    rows=[]
    for index,(x,y,yaw) in enumerate(points,start=1):
        accepted=nav.goToPose(make_goal(nav,x,y,yaw))
        if not accepted: rows.append([index,x,y,yaw,0,"","","rejected"]); continue
        start_sim=nav.get_clock().now(); start_wall=time.monotonic()
        while not nav.isTaskComplete():
            if time.monotonic()-start_wall>TIMEOUT: nav.cancelTask(); break
            time.sleep(0.2)
        elapsed=(nav.get_clock().now()-start_sim).nanoseconds/1e9; result=nav.getResult()
        reached=int(result==TaskResult.SUCCEEDED); feedback=nav.getFeedback()
        recoveries=getattr(feedback,"number_of_recoveries","") if feedback else ""
        rows.append([index,x,y,yaw,reached,round(elapsed,2),recoveries,str(result)])
    with open(csv_path,"w",newline="") as handle:
        writer=csv.writer(handle); writer.writerow(["goal","x","y","yaw","reached","time_s","recoveries","result"]); writer.writerows(rows)
    nav.get_logger().info(f"Reached {sum(int(row[4]) for row in rows)}/{len(rows)}; wrote {csv_path}")
    nav.destroy_node(); rclpy.shutdown(); return 0
if __name__=="__main__": raise SystemExit(main())
