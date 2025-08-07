from py_canoe import CANoe
from robot.api.deco import keyword
    
canoe_inst = CANoe()
config_path = r"C:\Users\Sup_C\OneDrive\Desktop\demo\test_demo1.cfg"

@keyword
def open_canoe():
    canoe_inst.open(config_path , visible = True, auto_save = True)

@keyword
def can_start_measurement():
    canoe_inst.start_measurement()

@keyword
def can_get_can_bus_statistics():
    canoe_inst.get_can_bus_statistics(channel = 2)

@keyword
def can_stop_measurement():
    canoe_inst.stop_measurement()

@keyword
def can_get_bus_database_info():
    canoe_inst.get_bus_database_info('CAN')

@keyword
def can_get_bus_nodes_info():
    canoe_inst.get_bus_nodes_info('CAN')

@keyword
def can_set_signal_value(bus, channel , message, signal, raw_value , value):
    canoe_inst.set_signal_value(bus, channel , message, signal, raw_value , value)

@keyword
def can_get_signal_full_name(bus , channel , message , signal):
    canoe_inst.get_signal_full_name(bus , channel , message , signal)

@keyword
def can_get_signal_value(bus , channel , message , signal , raw_value):
    canoe_inst.get_signal_value(bus , channel , message , signal , raw_value)

@keyword
def can_check_signal_online(bus , channel ,message ,signal):
    canoe_inst.check_signal_online(bus , channel ,message ,signal)

@keyword
def can_set_system_variable_value(variable , value ):
    canoe_inst.set_system_variable_value(variable , value )

@keyword
def can_get_system_variable_value( variable):
    canoe_inst.get_system_variable_value( variable)