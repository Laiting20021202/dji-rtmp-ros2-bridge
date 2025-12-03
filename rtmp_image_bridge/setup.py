from setuptools import setup

package_name = "rtmp_image_bridge"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/rtmp_receiver.launch.py"]),
        ("share/" + package_name + "/config", ["config/mediamtx.yml"]),
        ("share/" + package_name, ["README.md"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Your Name",
    maintainer_email="user@example.com",
    description="Receive RTMP stream and publish as ROS2 image",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "rtmp_receiver = rtmp_image_bridge.rtmp_receiver:main",
        ],
    },
)
