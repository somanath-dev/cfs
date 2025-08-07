from py_canoe import CANoe
import time

class TestPycanoe:
    canoe_config = r"C:\Users\Sup_C\OneDrive\Desktop\demo\test_demo1.cfg"

    def test_set_up(self):
        canoe_inst = CANoe()
        canoe_inst.open(self.canoe_config , visible = True , auto_save= True)
        canoe_inst.start_measurement()
        time.sleep(1)
        canoe_inst.stop_measurement()

    def test_bus_status(self):
        canoe_inst = CANoe()
        canoe_inst.open(self.canoe_config , visible= True , auto_save= True)
        canoe_inst.get_canoe_version_info()
        canoe_inst.start_measurement()
        time.sleep(2)
        canoe_inst.get_can_bus_statistics(channel=2)
        assert canoe_inst.stop_measurement()

    def test_bus_signal(self):
        canoe_inst = CANoe()
        canoe_inst.open(self.canoe_config, visible= True , auto_save= True)
        canoe_inst.start_measurement()
        canoe_inst.get_bus_databases_info('CAN')
        canoe_inst.get_bus_nodes_info('CAN')
        canoe_inst.start_measurement()
        time.sleep(2)
        canoe_inst.set_signal_value(bus='CAN',channel=2,message='Vehical_status1',signal='Horn_button',raw_value=True,value=1)
        canoe_inst.get_signal_full_name(bus='CAN', channel= 2 ,message='Vehical_status1', signal='Horn_button')
        canoe_inst.get_signal_value(bus='CAN', channel= 2, message='Vehical_status1', signal='Horn_button', raw_value=False)
        value = canoe_inst.get_signal_value(bus='CAN',channel=2,message='Vehical_status1',signal='Horn_button',raw_value=True)
        print("raw val after",value)
        
        canoe_inst.check_signal_online(bus='CAN',channel=2,message='Vehical_status1',signal='Horn_button')


        canoe_inst.stop_measurement()

    def test_sys_varible(self):
        canoe_inst = CANoe()
        canoe_inst.open(self.canoe_config , visible = True , auto_save= True)
        canoe_inst.start_measurement()
        time.sleep(2)
        canoe_inst.set_system_variable_value('sys_var_demo::Horn_Button',1)
        time.sleep(2)
        val = canoe_inst.get_system_variable_value('sys_var_demo::Horn_Button')
        assert val ==1
        time.sleep(2)
        canoe_inst.stop_measurement()

    def test_diag(self):
        caninst = CANoe()
        caninst.open(self.canoe_config, visible = True, auto_save = True)
        caninst.start_measurement()
        caninst.control_tester_present('Door', True)
        res = caninst.send_diag_request('Door','10 03')
        assert res == '50 03 00 00 00 00'
 
        res1 = caninst.send_diag_request('Door','27 03')
        assert res1 =='7F 27 12'
 
        caninst.stop_measurement()