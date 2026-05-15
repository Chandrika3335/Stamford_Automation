from common import *
from common_utils import *

vlan = 500
mac = "00-00-00-00-00-53"
ether_type = 8100
PRIORITY_0 = 0
PRIORITY_1 = 1
PRIORITY_2 = 2
PRIORITY_3 = 3
PRIORITY_4 = 4
PRIORITY_5 = 5
PRIORITY_6 = 6
PRIORITY_7 = 7
smac_1 = "00-00-00-00-00-11"
smac_2 = "00-00-00-00-00-12"
smac_3 = "00-00-00-00-00-13"
smac_4 = "00-00-00-00-00-14"
smac_5 = "00-00-00-00-00-15"
smac_6 = "00-00-00-00-00-16"
smac_7 = "00-00-00-00-00-17"
smac_8 = "00-00-00-00-00-18"
tagged = 1

def create_ports(sport, dport):
    stc_call(f'SMB::SmbCreate smb_1 {sport}')
    stc_call(f'SMB::SmbCreate smb_2 {dport}')
    stc_call('SMB::smb_1 SmbClearCounters')
    stc_call('SMB::smb_2 SmbClearCounters')

def create_traffic(smac, dmac, tagged = 0, vlan = 1, priority = 0, ether_type = 8100, SmbSetFrameLength = 1200, random=0, cfi=0):
    stc_call(f'SMB::smb_1 SmbSetDmac {dmac}')
    stc_call(f'SMB::smb_1 SmbSetSmac {smac}')
    if random == 1:
        stc_call(f'SMB::smb_1 SmbSetRandomFrameSize 1')
        stc_call(f'SMB::smb_1 SmbSetMinRandomLength 64')
        stc_call(f'SMB::smb_1 SmbSetMaxRandomLength 1518')
    else:
        stc_call(f'SMB::smb_1 SmbSetFrameLength 1200')
    if tagged == 1:
        stc_call(f'SMB::smb_1 SmbSetVlan {vlan}')
        stc_call(f'SMB::smb_1 SmbSetVlanPrio {priority}')
        if cfi == 1:
            stc_call(f'SMB::smb_1 SmbSetVlanCfi 1')
        stc_call(f'SMB::smb_1 SmbSetVlanTagId {ether_type}')
    stc_call(f'SMB::smb_1 SmbAddStream')

def send_traffic(traffic_type=""):
    stc.capt = {}
    stc_call('SMB::smb_2 SmbStartCapture')
    if traffic_type == "burst":
        stc_call('SMB::smb_1 SmbSetBurst 10')
        stc_call('SMB::smb_1 SmbRunBurst')
    else:
        stc_call('SMB::smb_1 SmbRunCont')
        time.sleep(5)
        stc_call('SMB::smb_1 SmbStop')
    stc_call("set capt_all [SMB::smb_2 SmbGetCapturedFrames 100]")
    stc_call("set capt [SMB::smb_2 SmbGetValue SmbCapture]")
    print("-------------------------------------------------------------")
    print(stc.capt)
    return stc.capt

class Test_TAS:
    '''
    To execute all the tests 2-DUT topology is required
    2 STC Ports--DUT1--1BB link----DUT2--1 STC Port
    '''
    def setup_class(self):
        if __class__.__name__ in DATA['testcases']:
            self.class_inputs = DATA['testcases'][__class__.__name__]
        else:
            self.class_inputs = DATA['testcases']

    def teardown_class(self):
        pass

    def setup_method(self,method):
        '''
        Making the device to default state before executing each test 
        '''
        if method.__name__ in self.class_inputs:
            DATA['test_inputs'] = self.class_inputs[method.__name__]
        else:
            DATA['test_inputs'] = self.class_inputs
        global PORT_COMMON, VLAN_COMMON, MAC_COMMON, MIRROR_COMMON, QOS_COMMON, TAS_COMMON, CBS_COMMON
        PORT_COMMON = copy.deepcopy(DATA['testcases']['PORT_COMMON'])
        VLAN_COMMON = copy.deepcopy(DATA['testcases']['VLAN_COMMON'])
        MAC_COMMON = copy.deepcopy(DATA['testcases']['MAC_COMMON'])
        MIRROR_COMMON = copy.deepcopy(DATA['testcases']['MIRROR_COMMON'])
        QOS_COMMON = copy.deepcopy(DATA['testcases']['QOS_COMMON'])
        TAS_COMMON = copy.deepcopy(DATA['testcases']['TAS_COMMON'])
        CBS_COMMON = copy.deepcopy(DATA['testcases']['CBS_COMMON'])

        for dut_id in range(1,int(Num_Duts)+1):
            dut_sel(dut_id)
            put_exec("startup-config","",DEL_CMD,"",f"Deleting Start-up Config")
            put_exec(DATA['test_inputs'],get_sid_value('SID_SYSTEM_RESTART'),POST_CMD,f"",f"Reloading Device")

    def sigle_dut_common_config(self):
        '''
        Common Configuration (pre-condition) for Single DUT test cases
        '''
        dut_sel(1)
        with allure.step("Vlan and queue mapping Configuration"):
            VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_VIDS'] = str(vlan)
            VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'] = []
            for vl in DutPorts_1:
                VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'].append({'SID_BBC_FDB_VRE_PMAP_PREF': vl,'SID_BBC_FDB_VRE_PMAP_SVRE': {'SID_BBC_FDB_VRE_PMAP_SVRE_VTX': 0}})
            put_exec(VLAN_COMMON['vlan_creation'],get_sid_value('SID_BBC_FDB_VRE'),POST_CMD,BRIDGE_KEYS,f"VLAN creation")
            get_exec(get_sid_value('SID_BBC_FDB_VRE'),IPTACH_BRIDGE_KEYS+f",0,\"{vlan}\"",f"Checking vlan-{vlan} configuration", FETCH_CMD)
            if validate_output(DATA_RES['SID_BBC_FDB_VRE'][0]['SID_BBC_FDB_VRE_VIDS'],f" == {vlan}", f"Error:VLAN-{vlan} not created"):
                for i in range(len(DutPorts_1)):
                    validate_output(DATA_RES['SID_BBC_FDB_VRE'][0]['SID_BBC_FDB_VRE_PMAP'][i]['SID_BBC_FDB_VRE_PMAP_PREF'],f" == {dutports[i]}", f"Error:VLAN-{vlan} is not created on {dutports[i]}")
            for i in list(set(DutPorts_1)):
                VLAN_COMMON['pvid_config']['SID_PORT_PVID'] = vlan
                put_exec(VLAN_COMMON['pvid_config'],get_sid_value('SID_PORT_PVID'),PUT_CMD,f"--key s:{i}",f"VLAN PVID creation")
                put_exec(VLAN_COMMON['port_c_type'],get_sid_value('SID_PORT_TYPE'),PUT_CMD,f"--key s:{i}",f"Port type to C-type")
                get_exec(get_sid_value('SID_PORT_TYPE'), f"\"{i}\"", f"Check the port type as C-TYPE", FETCH_CMD)
                validate_output(DATA_RES['SID_PORT_TYPE'], f" == {7002}", f"Error: C Type configuration is failed on port{i}")
                get_exec(get_sid_value('SID_PORT_PVID'), f"\"{i}\"", f"Check the PVID on port{i}", FETCH_CMD)
                validate_output(DATA_RES['SID_PORT_PVID'], f" == {vlan}", f"Error: PVID is not {vlan} on port{i}")
                put_exec(DATA['test_inputs'],get_sid_value('SID_BBC_FDB_VRE_PMAP'),DEL_CMD,f"--key s:b0,s:c0,i:0,s:1,i:{i}",f"Removing from vlan-1")
                put_exec(QOS_COMMON['ingress_queue_mapping'],get_sid_value('SID_DECODING_MAP'),PUT_CMD,f"--key s:{i}",f"Port Ingress Queue Mapping")
                put_exec(QOS_COMMON['egress_queue_mapping'],get_sid_value('SID_ENCODING_MAP'),PUT_CMD,f"--key s:{i}",f"Port Egress Queue Mapping")
                #Qos verification need to add here
        with allure.step("Vlan Static Mac creation on Egress Port"):
            MAC_COMMON['static_mac_creation']['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_PMAP']['SID_BBC_FDB_FE_PMAP_PREF'] =  DutPorts_1[1]
            MAC_COMMON['static_mac_creation']['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_VIDS'] =  str(vlan)
            put_exec(MAC_COMMON['static_mac_creation'],get_sid_value('SID_BBC_FDB_FE'),POST_CMD,f"--key s:b0,s:c0")
            get_exec(get_sid_value('SID_BBC_FDB_FE'),f"\"b0\",\"c0\",0,\"{vlan}\",\"{mac}\"",f"Get Operation on the key of the {mac} in the FDB using fetch command",FETCH_CMD)
            validate_output(DATA_RES['SID_BBC_FDB_FE'][0]['SID_BBC_FDB_FE_ADDR'].find(f"{mac}"),f" != {-1}", "Error:Static mac entry is not created")
            validate_output(DATA_RES['SID_BBC_FDB_FE'][0]['SID_BBC_FDB_FE_VIDS'],f" == {vlan} ", "Error: {mac} is not created with vlan- {vlan}")


    def multi_dut_common_config(self):
        '''
        Common Configuration (pre-condition) for Multi DUT configuration
        '''
        with allure.step("Vlan and queue mapping Configuration on DUT1"):
            dut_sel(1)
            VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_VIDS'] = str(vlan)
            VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'] = []
            involved_ports = DutPorts_1
            involved_ports.append(DutPorts_BB12[0])
            involved_ports = list(set(involved_ports))
            for vl in involved_ports:
                VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'].append({'SID_BBC_FDB_VRE_PMAP_PREF': vl,'SID_BBC_FDB_VRE_PMAP_SVRE': {'SID_BBC_FDB_VRE_PMAP_SVRE_VTX': 0}})
            put_exec(VLAN_COMMON['vlan_creation'],get_sid_value('SID_BBC_FDB_VRE'),POST_CMD,BRIDGE_KEYS,f"VLAN creation")
            get_exec(get_sid_value('SID_BBC_FDB_VRE'),IPTACH_BRIDGE_KEYS+f",0,\"{vlan}\"",f"Checking vlan-{vlan} configuration", FETCH_CMD)
            if validate_output(DATA_RES['SID_BBC_FDB_VRE'][0]['SID_BBC_FDB_VRE_VIDS'],f" == {vlan}", f"Error:VLAN-{vlan} not created"):
                for i in range(len(involved_ports)):
                    validate_output(DATA_RES['SID_BBC_FDB_VRE'][0]['SID_BBC_FDB_VRE_PMAP'][i]['SID_BBC_FDB_VRE_PMAP_PREF'],f" == {dutports[i]}", f"Error:VLAN-{vlan} is not created on {dutports[i]}")
            for val in involved_ports:
                VLAN_COMMON['pvid_config']['SID_PORT_PVID'] = vlan
                put_exec(VLAN_COMMON['pvid_config'],get_sid_value('SID_PORT_PVID'),PUT_CMD,f"--key s:{val}",f"VLAN PVID creation")
                put_exec(VLAN_COMMON['port_c_type'],get_sid_value('SID_PORT_TYPE'),PUT_CMD,f"--key s:{val}",f"Port type to C-type")
                get_exec(get_sid_value('SID_PORT_TYPE'), f"\"{val}\"", f"Check the port type as C-TYPE", FETCH_CMD)
                validate_output(DATA_RES['SID_PORT_TYPE'], f" == {7002}", f"Error: C Type configuration is failed on port{val}")
                get_exec(get_sid_value('SID_PORT_PVID'), f"\"{val}\"", f"Check the PVID on port{val}", FETCH_CMD)
                validate_output(DATA_RES['SID_PORT_PVID'], f" == {vlan}", f"Error: PVID is not {vlan} on port{val}")
                put_exec(DATA['test_inputs'],get_sid_value('SID_BBC_FDB_VRE_PMAP'),DEL_CMD,f"--key s:b0,s:c0,i:0,s:1,i:{val}",f"Removing from vlan-1")
                put_exec(QOS_COMMON['ingress_queue_mapping'],get_sid_value('SID_DECODING_MAP'),PUT_CMD,f"--key s:{val}",f"Port Ingress Queue Mapping")
                put_exec(QOS_COMMON['egress_queue_mapping'],get_sid_value('SID_ENCODING_MAP'),PUT_CMD,f"--key s:{val}",f"Port Egress Queue Mapping")
                #Qos verification  need to add here
        with allure.step("Vlan Static Mac creation on egress BB Port in Dut1"):
            MAC_COMMON['static_mac_creation']['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_PMAP']['SID_BBC_FDB_FE_PMAP_PREF'] =  DutPorts_BB12[0]
            MAC_COMMON['static_mac_creation']['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_VIDS'] =  str(vlan)
            put_exec(MAC_COMMON['static_mac_creation'],get_sid_value('SID_BBC_FDB_FE'),POST_CMD,f"--key s:b0,s:c0")
            get_exec(get_sid_value('SID_BBC_FDB_FE'),f"\"b0\",\"c0\",0,\"{vlan}\",\"{mac}\"",f"Get Operation on the key of the {mac} in the FDB using fetch command",FETCH_CMD)
            validate_output(DATA_RES['SID_BBC_FDB_FE'][0]['SID_BBC_FDB_FE_ADDR'].find(f"{mac}"),f" != {-1}", "Error:Static mac entry is not created")
            validate_output(DATA_RES['SID_BBC_FDB_FE'][0]['SID_BBC_FDB_FE_VIDS'],f" == {vlan} ", "Error: {mac} is not created with vlan- {vlan}")


        with allure.step("Vlan and queue mapping Configuration on DUT2"):
            dut_sel(2)
            VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_VIDS'] = str(vlan)
            VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'] = []
            involved_ports = DutPorts_2
            involved_ports.append(DutPorts_BB21[0])
            involved_ports = list(set(involved_ports))
            for vl in involved_ports:
                VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'].append({'SID_BBC_FDB_VRE_PMAP_PREF': vl,'SID_BBC_FDB_VRE_PMAP_SVRE': {'SID_BBC_FDB_VRE_PMAP_SVRE_VTX': 0}})
            put_exec(VLAN_COMMON['vlan_creation'],get_sid_value('SID_BBC_FDB_VRE'),POST_CMD,BRIDGE_KEYS,f"VLAN creation")
            for i in involved_ports:
                VLAN_COMMON['pvid_config']['SID_PORT_PVID'] = vlan
                put_exec(VLAN_COMMON['pvid_config'],get_sid_value('SID_PORT_PVID'),PUT_CMD,f"--key s:{i}",f"VLAN PVID creation")
                put_exec(VLAN_COMMON['port_c_type'],get_sid_value('SID_PORT_TYPE'),PUT_CMD,f"--key s:{i}",f"Port type to C-type")
                put_exec(DATA['test_inputs'],get_sid_value('SID_BBC_FDB_VRE_PMAP'),DEL_CMD,f"--key s:b0,s:c0,i:0,s:1,i:{i}",f"Removing from vlan-1")
                put_exec(QOS_COMMON['ingress_queue_mapping'],get_sid_value('SID_DECODING_MAP'),PUT_CMD,f"--key s:{i}",f"Port Ingress Queue Mapping")
                put_exec(QOS_COMMON['egress_queue_mapping'],get_sid_value('SID_ENCODING_MAP'),PUT_CMD,f"--key s:{i}",f"Port Egress Queue Mapping")
        with allure.step("Vlan Static Mac creation on Egress Port"):
            MAC_COMMON['static_mac_creation']['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_PMAP']['SID_BBC_FDB_FE_PMAP_PREF'] =  DutPorts_2[1]
            MAC_COMMON['static_mac_creation']['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_VIDS'] =  str(vlan)
            put_exec(MAC_COMMON['static_mac_creation'],get_sid_value('SID_BBC_FDB_FE'),POST_CMD,f"--key s:b0,s:c0")
            get_exec(get_sid_value('SID_BBC_FDB_FE'),f"\"b0\",\"c0\",0,\"{vlan}\",\"{mac}\"",f"Get Operation on the key of the {mac} in the FDB using fetch command",FETCH_CMD)
            validate_output(DATA_RES['SID_BBC_FDB_FE'][0]['SID_BBC_FDB_FE_ADDR'].find(f"{mac}"),f" != {-1}", "Error:Static mac entry is not created")
            validate_output(DATA_RES['SID_BBC_FDB_FE'][0]['SID_BBC_FDB_FE_VIDS'],f" == {vlan} ", "Error: {mac} is not created with vlan- {vlan}")
        dut_sel(1)


    def teardown_method(self):
        '''
        Rebooting device instead clearing individual configuration
        '''
        for dut_id in range(1,int(Num_Duts)+1):
            dut_sel(dut_id)
            put_exec("startup-config","",DEL_CMD,"",f"Deleting Start-up Config")
            put_exec(DATA['test_inputs'],get_sid_value('SID_SYSTEM_RESTART'),POST_CMD,f"",f"Reloading Device")
        #egress_port = ep = DutPorts_1[1]
        #put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),DEL_CMD,f"--key s:{ep}",f"Deleting SDU Configuration on Port {egress_port}")
        #TAS_COMMON['gate_enable_state']['SID_INTF_GATE_ENABLED'] = False
        #put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Disabling Gate on Port {egress_port}")
        #put_exec({},get_sid_value('SID_INTF_GATE_TABLE'),PUT_CMD,f"--key s:{ep}",f"Removing TAS configuration on {egress_port}")
        #get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port} after deleting config")
        #validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == False', "Error: TAS GATE configuration not disabled")

    @allure.feature("lm_qt_tas_time_segregation")
    def test_lm_qt_tas_time_segregation(self, **kwargs):
        '''
         Description
         ===========
         Verify that the traffic is time segregated based on the gate control list selected for different queues

         Test Steps
         =========
         1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress ports
         2. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q1 on T1-1, frame size 64, 100% load and VLAN tag 'VID-X'
         3. [Action, Tester] Capture the frames on T1-2 and start traffic stream on T1-1
         4. [Verify, Tester] Verify that the frames transmitted from T1-1 are received on T1-2 only during the gate open time for Q1 based on the captured frames time stamp
         5. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q2 (other than Q1) on T1-1, frame size 64 and VLAN tag 'VID-X' and start the traffic
         6. [Verify, Tester] Verify that the Q1 frames transmitted from T1-1 are received on T1-2 during Q1 gate open time and Q2 frames received during the best effort gate open time based on the captured frames time stamp
         7. [Action, DUT1] Delete the TAS configurations on port P1-2
         8. [Verify, DUT1] Verify that the TAS configurations are removed from port P1-2
         9. [Verify, Tester] Verify that both the earlier streams are now being transmitted without any traffic loss
         10. [Action, DUT1] Reconfigure the TAS configurations as earlier on port P1-2
         11. [Verify, DUT1] Verify that the TAS configurations are added back for port P1-2
         12. [Verify, Tester] Verify that the Q1 frames transmitted from T1-1 are received on T1-2 during Q1 gate open time and Q2 frames received during the best effort gate open time based on the captured frames time stamp
         13. Repeat the above test with Broadcast, Multicast and unknown Unicast traffic
         '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[1]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        with allure.step("Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_1[1])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_multiple_egress_ports")
    def test_lm_qt_tas_multiple_egress_ports(self, **kwargs):
        '''
         Description
         ===========
         Verify that if we have multiple egress ports, one with TAS configuration and other without TAS configuration, then no traffic drop is seen for the egress port without TAS configurations

        Test Steps
        ==========
        1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress ports and the total cycle time configured to max value
        2. [Action, DUT1] Enable port P1-3 and make it member of VLAN 'VID-X'
        3. [Verify, DUT1] Verify that port configurations on P1-3 are successful
        4. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q1 on T1-1, frame size 64, DMAC broadcast MAC and VLAN tag 'VID-X'. Add another stream for VLAN priority Q2 with remaining parameters similar to first stream. Make sure that the traffic rate is set to 100% port utilization of ingress port
        5. [Action, Tester] Capture the frames on T1-2 and T1-3 and start traffic stream on T1-1
        6. [Verify, Tester] Verify that the frames transmitted from T1-1 are received on T1-2 only during the gate open time for both the queues based on the captured frames time stamp and the system is stable
        7. [Verify, Tester] verify that at T1-3, no traffic drop is seen for both the traffic stream from T1-1
        '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[1]}",f"Clearing Status on {DutPorts_1[1]}")
        with allure.step("Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
            # On Non TAS Port
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[1]}",f"Verifying Queue stats on NON TAS port {DutPorts_1[1]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[1]}",f"Verifying Port stats on NON TAS port {DutPorts_1[1]}")

    @allure.feature("lm_qt_tas_over_unstable_port")
    def test_lm_qt_tas_over_unstable_port(self, **kwargs):
        '''
        Description
        ===========
        Verify that if the egress port on which TAS is enabled, is enabled and disabled multiple times, the TAS traffic pattern is recovered after the port comes up, verify that traffic starts following the TAS GCL entry pattern if TAS is disabled and enabled multiple times

        Test Steps
        ==========
        1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` with P1-1 as ingress and P1-2 as egress ports
        2. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q1 on T1-1, frame size 64 and VLAN tag 'VID-X'. Add another stream for VLAN priority Q2 with remaining parameters similar to first stream
        3. [Action, Tester] Capture the frames on T1-2 and T1-3 and start continuous traffic on T1-1
        4. [Verify, Tester] Verify that the frames transmitted from T1-1 are received on T1-2 only during the gate open time for both the queues based on the captured frames time stamp
        5. [Action, DUT1] Disable the port P1-2, wait for 1sec and then enable it back again
        6. [Verify, DUT1] Verify that the port P1-2 goes down and then comes back up
        7. [Verify, Tester] Verify that there is a frame loss for some time and then the frames transmitted are received on T1-2 only during the gate open time for both the queues based on the captured frames time stamp
        8. [Action/Verify, DUT1] Repeat steps- 5 to 7 for 3-5 times and verify that every time the traffic is recovering and start following the GCL traffic pattern
        9. [Action, DUT1] Disable TAS on port P1-2, wait for 1sec and then enable it back with the other TAS configurations same as in step-1
        10. [Verify, DUT1] Verify that the TAS configurations are restored back
        11. [Verify, Tester] Verify that the frames transmitted are received on T1-2 only during the gate open time for both the queues after the TAS configurations are restored
        12. [Action/Verify, DUT1] Repeat steps- 9 to 11 for 3-5 times and verify that every time the traffic is recovering and start following the GCL traffic pattern
        '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[1]}",f"Clearing Status on {DutPorts_1[1]}")
        with allure.step("Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
            # On Non TAS Port
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[1]}",f"Verifying Queue stats on NON TAS port {DutPorts_1[1]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[1]}",f"Verifying Port stats on NON TAS port {DutPorts_1[1]}")
        put_exec(PORT_COMMON['port_link_down'],get_sid_value('SID_INTF_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Shutdown egress port {egress_port}")
        get_exec(get_sid_value('SID_INTF_OPER_STATUS'),f"--key s:{ep}",f"Checking the port state of egress port {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[1]}",f"Clearing Status on {DutPorts_1[1]}")
        put_exec(PORT_COMMON['port_link_up'],get_sid_value('SID_INTF_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Link Up egress port {egress_port}")
        time.sleep(10)
        get_exec(get_sid_value('SID_INTF_OPER_STATUS'),f"--key s:{ep}",f"Checking the port state of egress port {egress_port}")
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
            # On Non TAS Port
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[1]}",f"Verifying Queue stats on NON TAS port {DutPorts_1[1]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[1]}",f"Verifying Port stats on NON TAS port {DutPorts_1[1]}")
            TAS_COMMON['gate_enable_state']['SID_INTF_GATE_ENABLED'] = False
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Disabling Gate on Port {egress_port}")
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == False', "Error: TAS GATE is not disabled")
            TAS_COMMON['gate_enable_state']['SID_INTF_GATE_ENABLED'] = True
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Disabling Gate on Port {egress_port}")
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[1]}",f"Clearing Status on {DutPorts_1[1]}")
        with allure.step("Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
            # On Non TAS Port
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[1]}",f"Verifying Queue stats on NON TAS port {DutPorts_1[1]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[1]}",f"Verifying Port stats on NON TAS port {DutPorts_1[1]}")

    @allure.feature("lm_qt_tas_config_save_reload")
    def test_lm_qt_tas_config_save_reload(self, **kwargs):
        '''
        Description
        ===========
        Verify that the TAS configuration have desired effect with save and reload

        Test Steps
        ==========
        1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress ports
        2. [Action, DUT1] Save the Configuration to start-up and Reload the device
        3. [Verify, DUT1] Verify that all previous TAS configurations are exist.
        4. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q1 on T1-1, frame size 64, 100% load and VLAN tag 'VID-X'
        5. [Action, Tester] Capture the frames on T1-2 and start traffic stream on T1-1
        6. [Verify, Tester] Verify that the frames transmitted from T1-1 are received on T1-2 only during the gate open time for Q1 based on the captured frames time stamp
        '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[1]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(DATA['test_inputs'],get_sid_value('SID_SYSTEM_SAVE_CONFIG'),POST_CMD,f"",f"Saving the Configuration")
        put_exec(DATA['test_inputs'],get_sid_value('SID_SYSTEM_RESTART'),POST_CMD,f"",f"Reloading Device")
        time.sleep(40)
        with allure.step("Verifying TAS Configuration After reload"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status after reload"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        with allure.step("Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_1[1])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_queuemaxsdu")
    def test_lm_qt_tas_queuemaxsdu(self, **kwargs):
        '''
        Description
        ===========
        Verify that the frames which exceed the queueMaxSDU size for a given queue is dropped

        Test Steps
        ==========
        1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress ports
        2. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q1 on T1-1, VLAN tag 'VID-X' and size equal to port MTU of port P1-2. Add another two streams for VLAN priority Q2 and Q3 respectively, with remaining parameters similar to first stream
        3. [Action, Tester] Capture the frames on T1-2 and start traffic stream on T1-1
        4. [Verify, Tester] Verify that the frames transmitted from T1-1 first stream are received on T1-2 only during the gate open time for Q1 and Q2, Q3 frames received during the best effort gate open time
        5. [Action, DUT1] Configure different queueMaxSDU size for queues Q1, Q2 and Q3 to values S1, S2 and S3 respectively, such that Port MTU>S1>S2>S3
        6. [Verify, DUT1] Verify that the queueMaxSDU configurations are applied to port P1-2
        7. [Action, Tester] Restart the frame capture on T1-2 and start traffic stream on T1-1
        8. [Verify, Tester] Verify that none of the frames from the earlier created traffic streams are now received on port T1-2 as queueMaxSDU for queues Q1, Q2 and Q3 is less than Port MTU
        9. [Action, Tester] Modify all the streams to frame size equal to S3 and start the traffic
        10. [Verify, Tester] Verify that the frames transmitted from T1-1 first stream are received on T1-2 only during the gate open time for Q1 and Q2 and Q3 frames received during the best effort gate open time
        11. [Action, Tester] Modify all the streams to frame size equal to S2 and start the traffic
        12. [Verify, Tester] Verify that the frames transmitted from T1-1 first stream are received on T1-2 only during the gate open time for Q1 and Q2 frames received during the best effort gate open time. Q3 frames should not be received as Q3 queueMaxSDU is less than S2
        13. [Action, Tester] Modify all the streams to frame size equal to S1 and start the traffic
        14. [Verify, Tester] Verify that the frames transmitted from T1-1 first stream are received on T1-2 only during the gate open time for Q1 and none of the Q2 and Q3 frames are received
        15. [Action, Tester] Modify all the streams to frame size less than S3 and start the traffic
        16. [Verify, Tester] Verify that the Q1 frames transmitted from T1-1 are received on T1-2 during Q1 gate open time and Q2 and Q3 frames received during the best effort gate open time
        '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        get_exec(get_sid_value('SID_INTF_MAX_FRAME_LEN'),f"--key s:{ep}",f"Checking the port MTU of {egress_port}")
        port_mtu_value = int(DATA_RES['SID_INTF_MAX_FRAME_LEN'])
        TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][6]['SID_INTF_GATE_QUEUE_MAX_SDU'] = 2000
        TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][5]['SID_INTF_GATE_QUEUE_MAX_SDU'] = 1500
        TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][4]['SID_INTF_GATE_QUEUE_MAX_SDU'] = 1000
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        for frm_size in [port_mtu_value, 2000, 1500, 1000]:
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[1]}",f"Clearing Status on {DutPorts_1[1]}")
            with allure.step(f"Doing the Test with frame_size {frm_size}. Port MTU is {port_mtu_value}"):
                with allure.step("Traffic Creation"):
                    create_ports(DutPorts_1[0], DutPorts_1[2])
                    create_traffic(smac_1, mac, tagged, vlan, PRIORITY_6, ether_type, frm_size)
                    create_traffic(smac_2, mac, tagged, vlan, PRIORITY_5, ether_type, frm_size)
                    create_traffic(smac_3, mac, tagged, vlan, PRIORITY_4, ether_type, frm_size)
                with allure.step("Send Traffic and Capture Traffic"):
                    capt = send_traffic("continuous")
                with allure.step("Checking the Counters"):
                    get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
                    get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
                    get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
                    get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_random_packet_size")
    def test_lm_qt_tas_random_packet_size(self, **kwargs):
        '''
        Description
        ===========
        Verify that the traffic is time segregated based on the gate control list selected for different queues when the traffic sent has frame size varying randomly
        Test Steps
        ==========
        1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress ports
        2. [Action, Tester] Create two traffic streams of continuous traffic with VLAN priority: Q1 and Q2 respectively on T1-1 and VLAN tag 'VID-X' and frame size selected to be random between 64-1518
        3. [Action, Tester] Capture the frames on T1-2 and start traffic streams on T1-1
        4. [Verify, Tester] Verify that the Q1 frames transmitted from T1-1 are received on T1-2 during Q1 gate open time and Q2 frames received during the best effort gate open time
        5. [Action, Tester] Run the traffic for 2 minutes and keep capturing the frames at T1-2
        6. [Verify, Tester] Compile the Q1 and Q2 frames data based on the captured frames on port T1-2 and make sure that the traffic for both queues followed the queue gate open timings irrespective of the frame size
        7. [Verify, Tester] For Q2 also check that Guard Band has been limiting the frames for Scheduled traffic of Q1 is not impacted in its gate open timing
        '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[1]}",f"Clearing Status on {DutPorts_1[1]}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        with allure.step("Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type, 1200, 1)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type, 1200, 1)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_with_frame_pre-emption")
    def test_lm_qt_tas_with_frame_pre_emption(self, **kwargs):
        '''
        Description
        ===========
        Verify that the Guard Band reduces when Frame Pre-emption is enabled for the Best Effort traffic queue

        Test Steps
        ==========
        1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_2_Dut_Common_Config`
        2. [Action/DUT1] Add TAS configurations on port B1-1:
           A) Enable gate parameter
           B) Configure cycle-time
           C) Configure control list length
           D) Configure control list for queue 'Q1'
           E) Configure control list for remaining queues
           F) Configure TAS config-change parameter
        3. [Verify, DUT1] Verify that the above TAS configuration is applied successfully on port B1-1
        4. [Action, Tester] Create two traffic streams of continuous traffic with VLAN priority: Q1 and Q2 respectively on T1-1 and VLAN tag 'VID-X'
        5. [Action, Tester] Capture the frames on T2-1 and start traffic streams on T1-1
        6. [Verify, Tester] Verify that the traffic for both queues is only seen on port T2-1 during the gate open time for that queue respectively. Keep note of the frames received for Q1 and Q2 during one gate open cycle
        7. [Action, DUT1] Configure all best effort traffic queues with FP enabled on B1-1
        8. [Verify, DUT1] Verify that the FP is enabled on the best effort queues on B1-1
        9. [Verify, DUT1/DUT2] Verify that the configuration is applied
        10. [Action, Tester] Capture the frames on T2-1 and start traffic streams on T1-1
        11. [Verify, Tester] Verify that the traffic for both queues is only seen on port T2-1 during the gate open time for that queue respectively. Compare the frames received during one Gate open cycle for Q2 with Step-6. The Q2 frames received now should be more than received in Step-6. Number of frames received for Q1 should not be impacted
        12. [Action, DUT1/DUT2] Remove the Frame Pre-emption configurations from both DUTs
        13. [Verify, DUT1/DUT2] Verify that the Frame Pre-emption is disabled on ports B1-1 and B2-1
        14. [Action, Tester] Capture the frames on T2-1 and start traffic streams on T1-1
        15. [Verify, Tester] Verify that the traffic for both queues is only seen on port T2-1 during the gate open time for that queue respectively. The number of frames received on one Gate open cycle for both queues should be same as in Step-6
        '''
        self.multi_dut_common_config()
        dut_sel(1)
        egress_port = ep = DutPorts_BB12[0]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            TAS_COMMON['gate_control_list']['SID_INTF_GATE_ADMIN_CTRL_LIST']['SID_INTF_GATE_ADMIN_CTRL_LIST_ENTRY'][0]['SID_INTF_GATE_ADMIN_CTRL_LIST_NAME'] = 23001
            TAS_COMMON['gate_control_list']['SID_INTF_GATE_ADMIN_CTRL_LIST']['SID_INTF_GATE_ADMIN_CTRL_LIST_ENTRY'][1]['SID_INTF_GATE_ADMIN_CTRL_LIST_NAME'] = 23002
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        for temp in ["non-fp","fp"]:
            if temp == "fp":
                dut_sel(1)
                PORT_COMMON['frame_preemption']['SID_FP_STATUS_TABLE']['SID_FP_PRIO_5'] = 1
                put_exec(PORT_COMMON['frame_preemption'],get_sid_value('SID_FP_STATUS_TABLE'),PUT_CMD,f"--key s:{ep}",f"Enabling Frame Pre-Emption on Queue-5")
                get_exec(get_sid_value('SID_FP_PRIO_5'),f"--key s:{ep}",f"Verifying Frame Pre-Emption on Queue-5")
                dut_sel(2)
                PORT_COMMON['frame_preemption']['SID_FP_STATUS_TABLE']['SID_FP_PRIO_5'] = 1
                put_exec(PORT_COMMON['frame_preemption'],get_sid_value('SID_FP_STATUS_TABLE'),PUT_CMD,f"--key s:{DutPorts_BB21[0]}",f"Enabling Frame Pre-Emption on Queue-5")
                get_exec(get_sid_value('SID_FP_PRIO_5'),f"--key s:{DutPorts_BB21[0]}",f"Verifying Frame Pre-Emption on Queue-5")
            dut_sel(2)
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_2[0]}",f"Clearing Status on {DutPorts_2[0]}")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_BB21[0]}",f"Clearing Status on {DutPorts_BB21[0]}")
            dut_sel(1)
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
            with allure.step(f"Traffic Creation for {temp}"):
                create_ports(DutPorts_1[0], DutPorts_2[0])
                create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type, 1600, 0)
                create_traffic(smac_2, mac, tagged, vlan, PRIORITY_5, ether_type, 1600, 0)
            with allure.step("Send Traffic and Capture Traffic"):
                capt = send_traffic("continuous")
            with allure.step(f"Checking the Counters with {temp}"):
                get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on BB12 port {egress_port}")
                get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
                get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on BB12 port {egress_port}")
                get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
                dut_sel(2)
                get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_BB21[0]}",f"Verifying Queue stats on BB21 port {DutPorts_BB21[0]}")
                get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_2[0]}",f"Verifying Queue stats on egress port {DutPorts_2[0]}")
                get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_BB21[0]}",f"Verifying Port stats on BB21 port {DutPorts_BB21[0]}")
                get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_2[0]}",f"Verifying port stats on egress port {DutPorts_2[0]}")

    @allure.feature("lm_qt_tas_cycle_time_boundary_values")
    def test_lm_qt_tas_cycle_time_boundary_values(self, **kwargs):
        '''
         Description
         ===========
         Verify that the traffic is time segregated based on the gate control list selected for different queues when the total cycle time is configured to min and max values

         Test Steps
         =========
         1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress ports and the total cycle time configured to max value
         2. [Action, DUT1] Modify the TAS configurations to have GCL entries for all the 8 queues, which means total 8 GCL entries
         3. [Verify, DUT1] Verify that the above TAS configurations are applied
         4. [Action, Tester] Create eight traffic streams of continuous traffic with VLAN priority: 0-7 respectively on T1-1, size 100 and VLAN tag 'VID-X'
         5. [Action, Tester] Capture the frames on T1-2 and start traffic stream on T1-1
         6. [Verify, Tester] Verify that the frames transmitted from T1-1 are received on T1-2 during gate open time for each queue based on the TAS configurations
         7. [Action, DUT1] Modify the TAS entry to change the total cycle time to the min allowed value, modify the internal GCL entries to fit into this minimum cycle time
         8. [Verify, DUT1] Verify that the TAS configurations are updated on port P1-2
         9. [Verify, Tester] Verify that the frames transmitted from T1-1 are received on T1-2 during gate open time for each queue based on the TAS configurations
         '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        cycle_time_max = 999999999
        cycle_time_min = 256
        cycle_time_ext_max = 999999999
        cycle_time_ext_min = 256
        for vl in [cycle_time_max, cycle_time_min]:
            with allure.step(f"With Cycle Time {vl}"):
                with allure.step("TAS configuration on egress port"):
                    put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
                    put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
                    CTRL_LIST = []
                    interval = int(vl/8)
                    CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 0, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': interval,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 1})
                    CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 1, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': interval,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 2})
                    CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 2, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': interval,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 4})
                    CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 3, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': interval,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 8})
                    CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 4, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': interval,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 16})
                    CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 5, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': interval,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 32})
                    CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 6, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': interval,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 64})
                    CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 7, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': interval,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 128})
                    TAS_COMMON['gate_control_list']['SID_INTF_GATE_ADMIN_CTRL_LIST']['SID_INTF_GATE_ADMIN_CTRL_LIST_ENTRY'] = CTRL_LIST
                    put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
                    TAS_COMMON['admin_cycle_time']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'] = vl
                    TAS_COMMON['admin_cycle_time']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'] = 1000000000
                    put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
                    put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
                    TAS_COMMON['admin_cycle_time_extension']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'] = cycle_time_ext_max if vl > 256 else cycle_time_ext_min
                    put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
                    put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling config change on Port {egress_port}")
                time.sleep(15)
                with allure.step("Verifying TAS Configuration"):
                    get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
                    validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
                with allure.step("Checking TAS Configuration applied to Device status"):
                    while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                        time.sleep(20)
                        get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
                    validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
                    validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
                    validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
                    validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
                    validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
                put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
                put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
                with allure.step("Traffic Creation"):
                    create_ports(DutPorts_1[0], DutPorts_1[2])
                    create_traffic(smac_1, mac, tagged, vlan, PRIORITY_0, ether_type)
                    create_traffic(smac_2, mac, tagged, vlan, PRIORITY_1, ether_type)
                    create_traffic(smac_3, mac, tagged, vlan, PRIORITY_2, ether_type)
                    create_traffic(smac_4, mac, tagged, vlan, PRIORITY_3, ether_type)
                    create_traffic(smac_5, mac, tagged, vlan, PRIORITY_4, ether_type)
                    create_traffic(smac_6, mac, tagged, vlan, PRIORITY_5, ether_type)
                    create_traffic(smac_7, mac, tagged, vlan, PRIORITY_6, ether_type)
                    create_traffic(smac_8, mac, tagged, vlan, PRIORITY_7, ether_type)
                with allure.step("Send Traffic and Capture Traffic"):
                    capt = send_traffic("continuous")
                with allure.step("Checking the Counters"):
                    get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
                    get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
                    get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
                    get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_short_scheduled_traffic")
    def test_lm_qt_tas_short_scheduled_traffic(self, **kwargs):
        '''
         Description
         ===========
         Verify that the scheduled traffic frame is still forwarded even if it does not fit into the configured Gate Open time interval

         Test Steps
         =========
         1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress port and the scheduled traffic Gate Open timing to small value
         2. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q1 on T1-1, large frame size and VLAN tag 'VID-X'
         3. [Action, Tester] Capture the frames on T1-2 and start traffic stream on T1-1
         4. [Verify, Tester] Verify that at least one frame transmitted from T1-1 is received on T1-2 during the gate open time for Q1
         5. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q2 (other than Q1) on T1-1 and VLAN tag 'VID-X' and start the traffic
         6. [Verify, Tester] Verify that at least one frame transmitted from T1-1 is received on T1-2 during the gate open time for Q1 and the Q2 frames are received during the Best Effort gate open time
         '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            CTRL_LIST = []
            CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 0, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': 1000000,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 1})
            TAS_COMMON['gate_control_list']['SID_INTF_GATE_ADMIN_CTRL_LIST']['SID_INTF_GATE_ADMIN_CTRL_LIST_ENTRY'] = CTRL_LIST
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        with allure.step("Traffic Creation with higher frame size"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, 1, vlan, PRIORITY_0, ether_type,7000)
            create_traffic(smac_2, mac, 1, vlan, PRIORITY_6, ether_type)
        with allure.step("Send Traffic with 7000 frame size and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
        with allure.step("Send Traffic with 7000 frame size on gcl created queue and best effort queue"):
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_0, ether_type,7000)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_max_gcl_entries")
    def test_lm_qt_tas_max_gcl_entries(self, **kwargs):
        '''
         Description
         ===========
         Verify that the Gate Control List works properly when it is configured to the Max supported entries

         Test Steps
         =========
         1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_2_Dut_Common_Config`
         2. [Action, Tester] Create 8 traffic streams of continuous traffic with VLAN priority: 0-7 respectively on T1-1 and VLAN tag 'VID-X'
         3. [Action, Tester] Capture the frames on T2-1 and start traffic streams on T1-1
         4. [Verify, Tester] Verify that all the frames transmitted from T1-1 are received on T2-1 without any drop
         5. [Action/DUT1] Add TAS configurations on port B1-1 with gate control list configured with supported GCL entries using the different combination of 8 queues and apply the configurations
         6. [Verify, DUT1] Verify that the above TAS configuration is applied successfully on port B1-1
         7. [Verify, Tester] Verify that the traffic for each queue is only seen on port T2-1 during the gate open time for that queue respectively
         8. [Action/DUT1] Modify the existing TAS configurations to delete some of the existing control list entries and gate open timings modified for certain queues on port B1-1
         9. [Verify, DUT1] Verify that the above TAS configuration is applied successfully on port B1-1
         10. [Verify, Tester] Verify that the traffic for each queue is only seen on port T2-1 during the gate open time for that queue respectively based on the modified configurations
         11. [Action/DUT1] Modify the existing TAS configurations to add back the deleted GCL entries to again have Max supported GCL entries
         12. [Verify, DUT1] Verify that the above TAS configuration is applied successfully on port B1-1
         13. [Verify, Tester] Verify that the traffic for each queue is only seen on port T2-1 during the gate open time for that queue respectively based on the modified configurations
         '''
        self.multi_dut_common_config()
        dut_sel(1)
        egress_port = ep = DutPorts_BB12[0]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            CTRL_LIST = []
            q_state = 0
            for vl in range(0,32):
                if q_state > 7:
                    q_state = 0
                CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': vl, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': 15480,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': pow(2,q_state)})
                q_state+=1
            TAS_COMMON['gate_control_list']['SID_INTF_GATE_ADMIN_CTRL_LIST']['SID_INTF_GATE_ADMIN_CTRL_LIST_ENTRY'] = CTRL_LIST
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            TAS_COMMON['admin_cycle_time']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'] = 1548000
            TAS_COMMON['admin_cycle_time']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'] = 1000000000

            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        with allure.step("Clearing the port statistics"):
            dut_sel(2)
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_2[0]}",f"Clearing Status on {DutPorts_2[0]}")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_BB21[0]}",f"Clearing Status on {DutPorts_BB21[0]}")
            dut_sel(1)
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        with allure.step(f"Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_2[0])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type, 600, 0)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_5, ether_type, 600, 0)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step(f"Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on BB12 port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on BB12 port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
            dut_sel(2)
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_BB21[0]}",f"Verifying Queue stats on BB21 port {DutPorts_BB21[0]}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_2[0]}",f"Verifying Queue stats on egress port {DutPorts_2[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_BB21[0]}",f"Verifying Port stats on BB21 port {DutPorts_BB21[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_2[0]}",f"Verifying port stats on egress port {DutPorts_2[0]}")

    @allure.feature("lm_qt_tas_GuardBand")
    def test_lm_qt_tas_GuardBand(self, **kwargs):
        '''
         Description
         ===========
         Verify that the Guard Band is set during the Best Effort traffic gate open window for seamless transmission of Scheduled Traffic. Note- Guard Band calculations are internal to the system and are not exposed to user. But as Guard Band is dependent on queueMaxSDU of best effort traffic, so we will use queueMaxSDU values to test Guard Band
         
         Test Steps
         =========
         1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress ports
         2. [Action, Tester] Create traffic stream of continuous traffic with VLAN priority: Q1 on T1-1, frame size 64 and VLAN tag 'VID-X'. Add another stream for VLAN priority Q2 with remaining parameters similar to first stream
         3. [Action, Tester] Capture the frames on T1-2 and start traffic stream on T1-1
         4. [Verify, Tester] Verify that the frames transmitted from T1-1 first stream are received on T1-2 only during the gate open time for Q1 and Q2 frames received during the best effort gate open time
         5. [Action, DUT1] Configure different queueMaxSDU size for all queues other than Q1 to value S1 such that Port MTU>S1
            Note: Make sure to reduce it by around 1000Bytes, so that we can see some significant difference in the number of frame passed in one open gate instance
         6. [Verify, DUT1] Verify that the queueMaxSDU configurations are applied to port P1-2
         7. [Action, Tester] Restart the frame capture on T1-2 and start traffic stream on T1-1
         8. [Verify, Tester] Verify that the Q1 frames transmitted from T1-1 are received on T1-2 during Q1 gate open time and Q2 frames received during the best effort gate open time. Also verify that the number of frames received for Q2 in one gate open instance for the queue is more than Step-4 as the guard band should be reduced. The Q1 number of frames should not be impacted.
         9. [Action, DUT1] Configure different queueMaxSDU size for all queues other than Q1 to new value S2 such that S1>S2
         10. [Verify, DUT1] Verify that the queueMaxSDU configurations are applied to port P1-2
         11. [Action, Tester] Restart the frame capture on T1-2 and start traffic stream on T1-1
         12. [Verify, Tester] Verify that the Q1 frames transmitted from T1-1 are received on T1-2 during Q1 gate open time and Q2 frames received during the best effort gate open time. Also verify that the number of frames received for Q2 in one gate open instance for the queue is more than in Step-4 and 7 as the guard band should be reduced further. Again, Q1 number of frames should not be impacted.
         13. [Action, DUT1] Configure queueMaxSDU for all queues to default
         14. [Verify, DUT1] Verify that the queueMaxSDU configurations are applied to port P1-2
         15. [Verify, Tester] Verify that the Q1 frames transmitted from T1-1 are received on T1-2 during Q1 gate open time and Q2 frames received during the best effort gate open time. Also verify that the number of frames received for Q2 and Q1 in one gate open instance for the queue is same as Step-4
         '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        with allure.step("Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
        for val in [1000,100,0]:
            get_exec(get_sid_value('SID_INTF_MAX_FRAME_LEN'),f"--key s:{ep}",f"Checking the port MTU of {egress_port}")
            port_mtu_value = int(DATA_RES['SID_INTF_MAX_FRAME_LEN'])
            if val == 1000:
                step_descr = "queueMaxSDU size for all queues other than Q1 to value S1 such that Port MTU>S1"
            elif val == 0:
                step_descr = "queueMaxSDU size for all queues to default"
            else:
                step_descr = "queueMaxSDU size for all queues other than Q1 to new value S2 such that S1>S2"
        with allure.step(step_descr):
            TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][0]['SID_INTF_GATE_QUEUE_MAX_SDU'] = val
            TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][1]['SID_INTF_GATE_QUEUE_MAX_SDU'] = val
            TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][2]['SID_INTF_GATE_QUEUE_MAX_SDU'] = val
            TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][3]['SID_INTF_GATE_QUEUE_MAX_SDU'] = val
            TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][4]['SID_INTF_GATE_QUEUE_MAX_SDU'] = val
            TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][5]['SID_INTF_GATE_QUEUE_MAX_SDU'] = val
            TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][6]['SID_INTF_GATE_QUEUE_MAX_SDU'] = val
            if val == 0: #default
                TAS_COMMON['sdu_table_creation']['SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'][6]['SID_INTF_GATE_QUEUE_MAX_SDU'] = val
            with allure.step("TAS configuration on egress port"):
                put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
                put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            with allure.step("Traffic Creation"):
                create_ports(DutPorts_1[0], DutPorts_1[2])
                create_traffic(smac_1, mac, tagged, vlan, PRIORITY_7, ether_type)
                create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
            with allure.step("Send Traffic and Capture Traffic"):
                capt = send_traffic("continuous")
            with allure.step("Checking the Counters"):
                get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
                get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
                get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
                get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_min_gate_open_time")
    def test_lm_qt_tas_min_gate_open_time(self, **kwargs):
        '''
         Description
         ===========
         Verify that when the GCL entry is configured with the gate open time matching the minimum time required to transmit the minimum or maximum size frame, atleast one frame is transmitted when the gate opens. Note- 1) MinFrameGateOpen = [((MinFrameSize + Preamble + SFD + IPG) * 8 Bits per Byte) / (link speed in Gig)] + GateDurationTolerance in ns. 2) MaxFrameGateOpen = [((MaxFrameSize + Preamble + SFD + IPG) * 8 Bits per Byte) / (link speed in Gig)] + GateDurationTolerance in ns
         Test Steps
         ==========
         1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config` in DUT1 with P1-1 as ingress and P1-2 as egress ports
         2. [Action, DUT1] Update the GCL entry for Q1 to match the gate open time for this queue to 'MinFrameGateOpen' time
         3. [Verify, DUT1] Verify that the updated TAS entry has been applied to port P1-2
         4. [Action, Tester] Create traffic stream with VLAN priority: Q1 on T1-1, size 'MinFrameSize' and VLAN tag 'VID-X' with synchronized transmission of frames only when Scheduled traffic gate is open on port P1-2, add another stream for Q2 with continuous traffic, frame size 64 and VLAN tag 'VID-X' on port T1-1
         5. [Action, Tester] Capture the frames on T1-2 and start traffic streams on T1-1
         6. [Verify, Tester] Verify that one frame of Q1 transmitted from T1-1 is received on T1-2 during one gate open instance and Q2 frames are received during the other time frame in the same cycle
         7. [Action, Tester] Stop the capture and traffic transmission
         8. [Action, DUT1] Modify the GCL entry for Q1 to match the gate open time for this queue to 'MaxFrameGateOpen' time now
         9. [Verify, DUT1] Verify that the updated TAS entry has been applied to port P1-2
         10. [Action, Tester] Update traffic stream with VLAN priority: Q1 on T1-1, size 'MaxFrameSize' and VLAN tag 'VID-X' with synchronized transmission of frames only when Scheduled traffic gate is open on port P1-2
         11. [Action, Tester] Start capture the frames on T1-2 and start traffic streams on T1-1
         12. [Verify, Tester] Verify that one frame of Q1 transmitted from T1-1 is received on T1-2 during one gate open instance and Q2 frames are received during the other time frame in the same cycle
         '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        minframe_gate_open = 100
        maxframe_gate_open = 1000000 
        for val in [minframe_gate_open,maxframe_gate_open]:
            with allure.step(f"TAS Testing {val}; minframeGateOpenTime={minframe_gate_open} and maxframeGateOpen={maxframe_gate_open}"):
                put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
                put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
                CTRL_LIST = []
                CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 0, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': val,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 1})
                TAS_COMMON['gate_control_list']['SID_INTF_GATE_ADMIN_CTRL_LIST']['SID_INTF_GATE_ADMIN_CTRL_LIST_ENTRY'] = CTRL_LIST
                put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
                put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
                put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
                put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
                put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            time.sleep(10)
            with allure.step("Verifying TAS Configuration"):
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
                validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
            with allure.step("Checking TAS Configuration applied to Device status"):
                while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                    time.sleep(20)
                    get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
            with allure.step("Traffic Creation with higher frame size"):
                create_ports(DutPorts_1[0], DutPorts_1[2])
                create_traffic(smac_1, mac, tagged, vlan, PRIORITY_0, ether_type,val)
                create_traffic(smac_2, mac, tagged, vlan, PRIORITY_6, ether_type)
            with allure.step(f"Send Traffic frame size {val} and Capture Traffic"):
                capt = send_traffic("continuous")
            with allure.step("Checking the Counters"):
                get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
                get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
                get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
                get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_under_subscribed_GCL-entries")
    def test_lm_qt_tas_under_subscribed_GCL_entries(self, **kwargs):
        '''
        Description
        ===========
        Verify that when the GCL entries made with total time less than the overall cycle time, the GCL entries are adjusted to follow the total cycle time. A) If the GCL entry time is less than the total cycle time, the last GCL entry is applied till the total cycle time expires.
        Test Steps
        ==========
        1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config`
        2. [Action/DUT1] Add TAS configurations on port B1-1 with gate control list configured with 2 entries one each for queue Q1 and Q2 respectively, such that the sum of time for both the GCL entries is less than the overall configured cycle time
        3. [Verify, DUT1] Verify that the above TAS configuration is applied successfully on port B1-1
        4. [Action, Tester] Create 2 traffic streams of continuous traffic with VLAN priority: Q1 and Q2 respectively on T1-1 and VLAN tag 'VID-X'
        5. [Action, Tester] Capture the frames on T2-1 and start traffic streams on T1-1
        6. [Verify, Tester] Verify that the traffic for both queues is only seen on port T2-1 during the gate open time for that queue respectively. The traffic for Q2 should continue further to the Gate open time set till the full cycle time completes
        '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            CTRL_LIST = []
            TAS_COMMON['admin_cycle_time'][' SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'] = 1
            TAS_COMMON['admin_cycle_time'][' SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'] = 1000
            CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 0, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': 400000,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 1})
            CTRL_LIST.append({'SID_INTF_GATE_ADMIN_CTRL_LIST_INDEX': 1, 'SID_INTF_GATE_ADMIN_CTRL_LIST_NAME': 23003, 'SID_INTF_GATE_ADMIN_CTRL_LIST_INTERVAL': 400000,'SID_INTF_GATE_ADMIN_CTRL_LIST_STATE': 2})
            TAS_COMMON['gate_control_list']['SID_INTF_GATE_ADMIN_CTRL_LIST']['SID_INTF_GATE_ADMIN_CTRL_LIST_ENTRY'] = CTRL_LIST

            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[1]}",f"Clearing Status on {DutPorts_1[1]}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        with allure.step("Traffic Creation"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_1, ether_type, 1200, 1)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_2, ether_type, 1200, 1)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")

    @allure.feature("lm_qt_tas_with_CBS")
    def test_lm_qt_tas_with_CBS(self, **kwargs):
        '''
        Description
        ===========
        Verify that when one of the best effort queues is configured for CBS, the traffic in best effort gate open instance is interspersed based on sendslope and idleslope and the CBS traffic takes priority over other BET
        Test Steps
        ==========
        1. [Action/Verify, DUT1] Create and verify configuration using `a:TAS_Single_Dut_Common_Config`
        2. [Action, DUT1] Configure queue shaper on queue Q2(Highest queue of the best effort traffic queues) with credits value Z on port P1-2
        3. [Verify, DUT-1] Verify queue shaper is configured
        4. [Action, Tester] Create traffic stream with VLAN priority: Q1 on T1-1 and VLAN tag 'VID-X' with synchronized transmission of frames only when Scheduled traffic gate is open on port P1-2. Add another stream for Q2 with 64B frame size and stream load Z. Add third stream with priority Q3 (any one of BET queues other than Q2) with large frame size
        5. [Action, Tester] Capture the frames on T1-2 and start traffic stream on T1-1
        6. [Verify, Tester] Verify that all the Q1 frames transmitted from T1-1 are received on T1-2 without any drops. During the Best Effort Gate open time, Q2 traffic should take priority over Q3 traffic and Q2 traffic should be interspersed due to sendslope and idleslope
        7. [Verify, Tester] Verify that the latency follows the following pattern: Q1 Lat < Q2 Lat < Q3 Lat
        8. [Action, Tester] Modify the Q2 stream to increase the load over Z
        9. [Verify, Tester] Verify that the traffic pattern remains same as Step-6 with Q2 traffic also shaped to value Z and all extra traffic dropped. Also, the latency pattern remains same as Step-7
        '''
        self.sigle_dut_common_config()
        egress_port = ep = DutPorts_1[2]
        with allure.step("TAS configuration on egress port"):
            put_exec(TAS_COMMON['sdu_table_creation'],get_sid_value('SID_INTF_GATE_QUEUE_MAX_SDU_TABLE'),PUT_CMD,f"--key s:{ep}",f"SDU Configuration on Port {egress_port}")
            put_exec(TAS_COMMON['gate_enable_state'],get_sid_value('SID_INTF_GATE_ENABLED'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
            put_exec(TAS_COMMON['gate_control_list'],get_sid_value('SID_INTF_GATE_ADMIN_CTRL_LIST'),PUT_CMD,f"--key s:{ep}",f"Admin Control List on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_base_time'],get_sid_value('SID_INTF_GATE_ADMIN_BASE_TIME'),PUT_CMD,f"--key s:{ep}",f"Admin base Time on Port {egress_port}")
            put_exec(TAS_COMMON['admin_cycle_time_extension'],get_sid_value('SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'),PUT_CMD,f"--key s:{ep}",f"Admin Cycle Time extension on Port {egress_port}")
            put_exec(TAS_COMMON['config_change'],get_sid_value('SID_INTF_GATE_CONFIG_CHANGE'),PUT_CMD,f"--key s:{ep}",f"Enabling Gate on Port {egress_port}")
        time.sleep(10)
        with allure.step("Verifying TAS Configuration"):
            get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying TAS status on egress port {egress_port}")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ENABLED'],' == True', "Error: TAS GATE is not enabled")
        with allure.step("Checking TAS Configuration applied to Device status"):
            while DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_CONFIG_PENDING'] != False:
                time.sleep(20)
                get_exec(get_sid_value('SID_INTF_GATE_TABLE'),f"--key s:{ep}",f"Verifying Configuration applied status (CONFIG_PENDING)")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_NUM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_NUM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME']['SID_INTF_GATE_ADMIN_CYCLE_TIME_DENOM'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME']['SID_INTF_GATE_OPER_CYCLE_TIME_DENOM']}", "Error: Cycle Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_SEC'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_SEC']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_BASE_TIME']['SID_INTF_GATE_ADMIN_BASE_TIME_NANO'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_BASE_TIME']['SID_INTF_GATE_OPER_BASE_TIME_NANO']}", "Error: Base Time Configuration failed")
            validate_output(DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_ADMIN_CYCLE_TIME_EXT'], f" == {DATA_RES['SID_INTF_GATE_TABLE']['SID_INTF_GATE_OPER_CYCLE_TIME_EXT']}", "Error: Cycle Time extension Configuration failed")
        ##CBS Config - Need to check
        with allure.step("CBS configuration"):
            put_exec(CBS_COMMON['enable_cbs'],get_sid_value('SID_INTF_TCS_TYPE'),PUT_CMD,f"--key s:{ep},i:2",f"Enabling CBS on Queue-2 on port {ep}")
            put_exec(CBS_COMMON['idle_scope_config'],get_sid_value('SID_INTF_TCS_CB_IDLE'),PUT_CMD,f"--key s:{ep},i:2",f"Enabling idle scope on Queue-2, port {ep}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[1]}",f"Clearing Status on {DutPorts_1[1]}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{ep}",f"Clearing Status on {egress_port}")
        put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{DutPorts_1[0]}",f"Clearing Status on {DutPorts_1[0]}")
        with allure.step("Traffic Creation with Q1-TAS-64 bit, Q2-CBS,Q3-Normal-Large Size"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_1, ether_type, 64)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_2, ether_type, 64, 0, 1)
            create_traffic(smac_3, mac, tagged, vlan, PRIORITY_3, ether_type, 1200)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
        with allure.step("Traffic Creation with Q1-TAS-64 bit, Q2-CBS-More Load than configured,Q3-Normal-Large Size"):
            create_ports(DutPorts_1[0], DutPorts_1[2])
            create_traffic(smac_1, mac, tagged, vlan, PRIORITY_1, ether_type, 64)
            create_traffic(smac_2, mac, tagged, vlan, PRIORITY_2, ether_type, 64, 0, 1)
            create_traffic(smac_3, mac, tagged, vlan, PRIORITY_3, ether_type, 1200)
        with allure.step("Send Traffic and Capture Traffic"):
            capt = send_traffic("continuous")
        with allure.step("Checking the Counters"):
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{ep}",f"Verifying Queue stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_TRAFFIC_CLASS'),f"--key s:{DutPorts_1[0]}",f"Verifying Queue stats on ingress port {DutPorts_1[0]}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{ep}",f"Verifying Port stats on egress port {egress_port}")
            get_exec(get_sid_value('SID_INTF_PORT_STATI'),f"--key s:{DutPorts_1[0]}",f"Verifying port stats on ingress port {DutPorts_1[0]}")
