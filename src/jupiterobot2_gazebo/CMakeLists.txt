cmake_minimum_required(VERSION 3.8)
project(jupiterobot2_gazebo)

find_package(ament_cmake REQUIRED)

# Launch files, Fortress worlds, saved maps, SLAM/bridge configs, building models
install(
  DIRECTORY launch worlds config maps gazebo_building
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  scripts/custom_teleop.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
