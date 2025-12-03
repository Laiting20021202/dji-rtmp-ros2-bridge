import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/laiting/Desktop/NTHU_HRC_lab/uav/install/rtmp_image_bridge'
