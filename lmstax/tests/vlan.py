from common import *
from test_common_procs import *

class Test_VLAN:

    def setup_class(self):
        if __class__.__name__ in DATA['testcases']:
            self.class_inputs = DATA['testcases'][__class__.__name__]
        else:
            self.class_inputs = DATA['testcases']

    def teardown_class(self):
        pass

    def setup_method(self,method):
        if method.__name__ in self.class_inputs:
            DATA['test_inputs'] = self.class_inputs[method.__name__]
        else:
            DATA['test_inputs'] = self.class_inputs
        put_exec(DATA['testcases']['common'],get_sid_value('SID_SYSTEM_RESTART'))

    def teardown_method(self):
        pass


    def test_lm_qt_l2_vlan(self, **kwargs):
        '''
         Description
         ===========
         Verify the basic COAP operation for ports based VLAN configurations

         Test Steps
         =========
         1.  [Action, DUT] Reset device to bring it in default configuration
         2.  [Verify, DUT] Verify that the by default ingress filtering is disabled, acceptable frame is all, port-type is unaware, and PVID is VLAN-1
         3.  [Action, DUT] Configure ports P1-P4 to the member of VLAN X using post operation
         4.  [Verify, DUT] Verify that VLAN X is added in VLAN table and ports P1-P4 are associated to VLAN X
         5.  [Action, DUT] Clear statistics for ports P1-P4, before test scenarios
         6.  [Action, DUT] Clear MAC address table
         7.  [Action, Tester] Send VLAN X tagged traffic from TG-1
         8.  [Verify, DUT] Verify that traffic forwards to ports P2-P4 and mac is learnt for PVID
         9.  [Action, DUT] Configure ports P1-P4 to the member of VLAN Y using put operation
         10.  [Verify, DUT] Verify that VLAN table is updated with only VLAN Y configuration and ports P1-P4 are associated to VLAN Y
         11.  [Action, DUT] Configure ports P1 port-type to C-port
         12.  [Verify, DUT] Verify that the configurations are reflected to the device
         13.  [Action, DUT] Clear statistics for ports P1-P4
         14.  [Action, DUT] Clear MAC address table, before test scenarios
         15.  [Action, Tester] Send VLAN Y tagged traffic from TG-1
         16.  [Verify, DUT] Verify that traffic forwards to ports P2-P4 and mac is learnt for VLAN Y
         17.  [Action, DUT] Delete VLAN Y using del operation
         18.  [Verify, DUT] Verify that the VLAN Y configurations deleted from the device
 
        '''
        vlan_initial_config()
        vfy_vlan_default_cfg(DutPorts_1)
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        del_stc_stream()

        create_vlan(vlan_y,DutPorts_1)
        config_port_type("c-port", DutPorts_1[0])
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_y, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
        config_port_type("c-port", DutPorts_1[0])
        del_VLAN_entry(vlan_y)

    def test_lm_qt_l2_vlan_C_port_ingress_filtering_disabled_enabled_acceptable_frame_all(self, **kwargs):

        '''
         Description
         ===========
         Verify that the port-type C-port, acceptable frame is all and traffic is forwarded to respective ports based on VLAN configurations.

         Test Steps
         =========
         1.  [Action, DUT] Configure ports P1-1-P1-4 to the member of VLAN X and Y
         2.  [Verify, DUT] Verify that the configurations are reflected to the device
         3.  [Action, DUT] Configure ingress ports P1-1 port-type to C-port
         4.  [Verify, DUT] Verify that the configurations are reflected to the device
         5.  [Verify, DUT] Verify that the by default acceptable frame is all for ingress port P1-1
         6.  [Action, DUT] Configure PVID at ingress port P1-1 to VLAN Y
         7.  [Verify, DUT] Verify that the configurations are reflected to the device
         8.  Clear statistics for ports P1-1-P1-4, before test scenarios
         9.  Clear MAC address table, before test scenarios
         10. Execute test steps mentioned with below combinations
         11. Perform the test on different ports as ingress and egress ports as stated in the table below.
         ----
         +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         | S.No. | Ingress-Filter | Port-type-@egress | VLAN-Untagged | Traffic sent  | MAC learning | Result  |       Expected traffic @egress                                                         |
         + ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         |  1    | Enable/Disable | C-port P1-2-P1-4  |       Y       | Untagged      | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  2    | Enable/Disable | C-port P1-2-P1-4  |       Z       | Untagged      | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 of VLAN Y                                                            |
         |  3    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 8100 & VLAN X | VLAN X       | Forward |  Tagged-TPID 8100 of VLAN X                                                            |
         |  4    | Enable/Disable | C-port P1-2-P1-4  |       X       | 8100 & VLAN X | VLAN X       | Forward |  Untagged                                                                              |
         |  5    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN X | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 of VLAN X                                                            |
         |  6    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN X | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 88a8 VLAN X and outer tag TPID 8100 and VLAN Y        |
         |  7    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 8100 & VLAN 0 | VLAN Y(PVID) | Forward |  Untagged (Aware port classify a priority-tagged frame to the PVID)                    |
         |  8    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 8100 & VLAN 0 | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 and VLAN Y                                                           |
         |  9    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN 0 | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  10   | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN 0 | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 and VLAN Y                                                           |
         |  11A  | Enable         | C-port P1-2-P1-4  |       Y       | 8100 & VLAN A | No Learning  | Filter  |  No traffic                                                                            |
         |  11B  | Disable        | C-port P1-2-P1-4  |       Y       | 8100 & VLAN A | VLAN A       | Filter  |  No traffic                                                                            |
         |  12   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN A | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 88a8 and VLAN A and outer tag TPID 8100 and VLAN Y    |
         |  13   | Enable/Disable | S-port P1-2-P1-4  |       Y       | Untagged      | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  14   | Enable/Disable | S-port P1-2-P1-4  |       Z       | Untagged      | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN Y                                                           |
         |  15   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN X | VLAN X       | Forward |  Tagged-TPID 88a8 and VLAN X                                                           |
         |  16   | Enable/Disable | S-port P1-2-P1-4  |       X       | 8100 & VLAN X | VLAN X       | Forward |  Untagged                                                                              |
         |  17   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN Y | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN Y                                                           |
         |  18   | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN Y | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 88a8 and VLAN Y and outer tag TPID 88a8 and VLAN Y    |
         +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         ----
        '''

        vlan_initial_config()
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        config_vlan_transmitted(1,  DutPorts_1[1])
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        create_vlan(vlan_y,DutPorts_1,"POST_CMD")
        create_vlan(vlan_z,DutPorts_1,"POST_CMD")
        config_port_type("c-port", DutPorts_1[0])
        config_pvid(vlan_y, DutPorts_1[0])
        ingress_filter = ["enabled", "disabled"]
        for ingress_filter_rule in ingress_filter:
            if ingress_filter_rule == "enabled":
                config_ingrees_filter("enable", DutPorts_1[1])

            elif ingress_filter_rule == "disabled":
                config_ingrees_filter("disable", DutPorts_1[0])
                config_vlan_transmitted(vlan_z,DutPorts_1[1])

            print("Step-1")
############## STEP-1 ###################################################################
            config_port_type("c-port", DutPorts_1[1])
            config_vlan_transmitted(vlan_y,DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-2")
############## STEP-2 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1])
            config_vlan_transmitted(vlan_z,  DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()

            print("Step-3")
############## STEP-3 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
            del_stc_stream()

            print("Step-4")
############## STEP-4 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()
    
            print("Step-5")
############## STEP-5 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag)
            del_stc_stream()

            print("Step-6")
############## STEP-6 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag, vlan_y, ctag)
            del_stc_stream()

            print("Step-7")
############## STEP-7 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()
    
            print("Step-8")
############## STEP-8 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()

            print("Step-9")
############## STEP-9 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-10")
############## STEP-10 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()

            print("Step-11")
############## STEP-11 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            if ingress_filter_rule == "enabled":
                vfy_fdb_entry()
            elif ingress_filter_rule == "disabled":
                vfy_fdb_entry(vlan_a, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-12")
############## STEP-12 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_a, stag, vlan_y, ctag)
            del_stc_stream()

            print("Step-13")
############## STEP-13 ###################################################################
            config_port_type("s-port", DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-14")
############## STEP-14 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()

            print("Step-15")
############## STEP-15 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag)
            del_stc_stream()

            print("Step-16")
############## STEP-16 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-17")
############## STEP-17 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()

            print("Step-18")
############## STEP-18 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag, vlan_y, stag)
            del_stc_stream()


    def test_lm_qt_l2_vlan_C_port_ingress_filtering_disabled_enabled_acceptable_frame_vlan_tagged(self, **kwargs):
        '''
         Description
         ===========
         Verify that the port-type is C-port, acceptable frame is VLAN-Tagged and traffic is forwarded to respective ports based on VLAN configurations.

         Test Steps
         =========
         1. [Action, DUT] Configure ports P1-1-P1-4 to the member of VLAN X and VLAN Y
         2. [Verify, DUT] Verify that the configurations are reflected to the device
         3. [Action, DUT] Configure ingress port P1-1 port-type to C-port
         4. [Verify, DUT] Verify that the configurations are reflected to the device
         5. [Action, DUT] Configure acceptable frame to Vlan-Tagged for ports P1-1
         6. [Action, DUT] Configure PVID at ingress port P1-1 to VLAN Y
         7. [Verify, DUT] Verify that the configurations are reflected to the device
         8. Clear statistics for ports P1-1-P1-4, before test scenarios
         9. Clear MAC address table, before test scenarios
         10. Execute test steps mentioned with below combinations
         11. Perform the test on different ports as ingress and egress ports as stated in the table below.
         ----

          +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
          | S.No. | Ingress-Filter | Port-type-@egress | VLAN-Untagged | Traffic sent  | MAC learning | Result  |       Expected traffic @egress                                                         |
          + ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
          |  1    | Enable/Disable | C-port P1-2-P1-4  |       Y       | Untagged      | No Learning  | Filter  |  No Traffic                                                                            |
          |  2    | Enable/Disable | C-port P1-2-P1-4  |       Z       | Untagged      | No Learning  | Filter  |  No Traffic                                                                            |
          |  3    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 8100 & VLAN X | VLAN X       | Forward |  Tagged-TPID 8100 of VLAN X                                                            |
          |  4    | Enable/Disable | C-port P1-2-P1-4  |       X       | 8100 & VLAN X | VLAN X       | Forward |  Untagged                                                                              |
          |  5    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN X | No Learning  | Filter  |  No Traffic                                                                            |
          |  6    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN X | No Learning  | Filter  |  No Traffic                                                                            |
          |  7    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 8100 & VLAN 0 | No Learning  | Filter  |  No Traffic                                                                            |
          |  8    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 8100 & VLAN 0 | No Learning  | Filter  |  No Traffic                                                                            |
          |  9    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN 0 | No Learning  | Filter  |  No Traffic                                                                            |
          |  10   | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN 0 | No Learning  | Filter  |  No Traffic                                                                            |
          |  11   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 8100 & VLAN A | No Learning  | Filter  |  No Traffic                                                                            |
          |  12   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN A | No Learning  | Filter  |  No Traffic                                                                            |
          |  13   | Enable/Disable | S-port P1-2-P1-4  |       Y       | Untagged      | No Learning  | Filter  |  No Traffic                                                                            |
          |  14   | Enable/Disable | S-port P1-2-P1-4  |       Z       | Untagged      | No Learning  | Filter  |  No Traffic                                                                            |
          |  15   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN X | VLAN X       | Forward |  Tagged-TPID 88a8 and VLAN X                                                           |
          |  16   | Enable/Disable | S-port P1-2-P1-4  |       X       | 8100 & VLAN X | VLAN X       | Forward |  Untagged                                                                              |
          |  17   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN Y | No Learning  | Filter  |  No Traffic                                                                            |
          |  18   | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN Y | No Learning  | Filter  |  No Traffic                                                                            |
          +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

         ----

         '''

        vlan_initial_config()
        vfy_vlan_default_cfg(DutPorts_1)
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        config_acceptable_frame_typ("tag", DutPorts_1[0])
        config_vlan_transmitted(1,  DutPorts_1[1])
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        create_vlan(vlan_y,DutPorts_1,"POST_CMD")
        create_vlan(vlan_z,DutPorts_1,"POST_CMD")
        config_port_type("c-port", DutPorts_1[0])
        config_pvid(vlan_y, DutPorts_1[0])
        config_port_type("c-port", DutPorts_1[1])
        ingress_filter = ["enabled", "disabled"]
        for ingress_filter_rule in ingress_filter:
            if ingress_filter_rule == "enabled":
                config_port_type("c-port", DutPorts_1[1])
                config_ingrees_filter("enable", DutPorts_1[0])

            elif ingress_filter_rule == "disabled":
                config_vlan_transmitted(vlan_z, DutPorts_1[1])
                config_port_type("c-port", DutPorts_1[1])
                config_ingrees_filter("disable", DutPorts_1[0])

            print("Step-1")
############## STEP-1 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-2")
############## STEP-2 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1])
            config_vlan_transmitted(vlan_z,  DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-3")
############## STEP-3 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
            del_stc_stream()

            print("Step-4")
############## STEP-4 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-5")
############## STEP-5 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-6")
############## STEP-6 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-7")
############## STEP-7 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-8")
############## STEP-8 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-9")
############## STEP-9 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()
        
            print("Step-10")
############## STEP-10 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-11")
############## STEP-11 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-12")
############## STEP-12 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-13")
############## STEP-13 ###################################################################
            config_port_type("s-port", DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-14")
############## STEP-14 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-15")
############## STEP-15 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag)
            del_stc_stream()

            print("Step-16")
############## STEP-16 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-17")
############## STEP-17 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-18")
############## STEP-18 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()



    def test_lm_qt_l2_vlan_C_port_ingress_filtering_disabled_enabled_acceptable_frame_vlan_untagged(self, **kwargs):

        '''
         Description
         ===========
         Verify that the port-type is C-port, acceptable frame is untagged and priority tagged and traffic is forwarded to respective ports based on VLAN configurations.

         Test Steps
         =========
         1. [Action, DUT] Configure ports P1-1-P1-4 to the member of VLAN X and VLAN Y
         2. [Verify, DUT] Verify that the configurations are reflected to the device
         3. [Action, DUT] Configure ingress port P1-1 port-type to C-port
         4. [Verify, DUT] Verify that the configurations are reflected to the device
         5. [Action, DUT] Configure acceptable frame to Untagged for ports P1-1
         6. [Action, DUT] Configure PVID at ingress port P1-1 to VLAN Y
         7. [Verify, DUT] Verify that the configurations are reflected to the device
         8. Clear statistics for ports P1-1-P1-4, before test scenarios
         9. Clear MAC address table, before test scenarios
         10. Execute test steps mentioned with below combinations
         11. Perform the test on different ports as ingress and egress ports as stated in the table below.
         ----

          +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
          | S.No. | Ingress-Filter | Port-type-@egress | VLAN-Untagged | Traffic sent  | MAC learning | Result  |       Expected traffic @egress                                                         |
          + ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
          |  1    | Enable/Disable | C-port P1-2-P1-4  |       Y       | Untagged      | VLAN Y(PVID) | Forward |  Untagged                                                                              |
          |  2    | Enable/Disable | C-port P1-2-P1-4  |       Z       | Untagged      | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 of VLAN Y                                                            |
          |  3    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 8100 & VLAN X | No Learning  | Filter  |  No Traffic                                                                            |
          |  4    | Enable/Disable | C-port P1-2-P1-4  |       X       | 8100 & VLAN X | No Learning  | Filter  |  No Traffic                                                                            |
          |  5    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN X | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 of VLAN X                                                            |
          |  6    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN X | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 88a8 VLAN X and outer tag TPID 8100 and VLAN Y        |
          |  7    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 8100 & VLAN 0 | VLAN Y(PVID) | Forward |  Untagged (Aware port classify a priority-tagged frame to the PVID)                    |
          |  8    | Enable/Disable | C-port P1-2-P1-4  |       Z       | 8100 & VLAN 0 | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 and VLAN Y                                                           |
          |  9    | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN 0 | VLAN Y(PVID) | Forward |  Untagged                                                                              |
          |  10   | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN 0 | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 and VLAN Y                                                           |
          |  11   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 8100 & VLAN A | No Learning  | Filter  |  No traffic                                                                            |
          |  12   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN A | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 88a8 and VLAN A and outer tag TPID 8100 and VLAN Y    |
          |  13   | Enable/Disable | S-port P1-2-P1-4  |       Y       | Untagged      | VLAN Y(PVID) | Forward |  Untagged                                                                              |
          |  14   | Enable/Disable | S-port P1-2-P1-4  |       Z       | Untagged      | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN Y                                                           |
          |  15   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN X | No Learning  | Filter  |  No Traffic                                                                            |
          |  16   | Enable/Disable | S-port P1-2-P1-4  |       X       | 8100 & VLAN X | No Learning  | Filter  |  No Traffic                                                                            |
          |  17   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN Y | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN Y                                                           |
          |  18   | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN Y | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 88a8 and VLAN Y and outer tag TPID 88a8 and VLAN Y    |
          +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

         ----

         '''

        vlan_initial_config()
        vfy_vlan_default_cfg(DutPorts_1)
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        config_acceptable_frame_typ("untag", DutPorts_1[0])
        config_vlan_transmitted(1,  DutPorts_1[1])
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        create_vlan(vlan_y,DutPorts_1,"POST_CMD")
        create_vlan(vlan_z,DutPorts_1,"POST_CMD")
        config_port_type("c-port", DutPorts_1[0])
        config_pvid(vlan_y, DutPorts_1[0])
        config_port_type("c-port", DutPorts_1[1])
        ingress_filter = ["enabled", "disabled"]

        for ingress_filter_rule in ingress_filter:
            if ingress_filter_rule == "enabled":
                config_port_type("c-port", DutPorts_1[1])
                config_ingrees_filter("enable", DutPorts_1[0])

            elif ingress_filter_rule == "disabled":
                config_vlan_transmitted(vlan_z, DutPorts_1[1])
                config_port_type("c-port", DutPorts_1[1])
                config_ingrees_filter("disable", DutPorts_1[0])

            print("Step-1")
############## STEP-1 ###################################################################
            config_port_type("c-port", DutPorts_1[1])
            config_vlan_transmitted(vlan_y,DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()
    
            print("Step-2")
############## STEP-2 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1])
            config_vlan_transmitted(vlan_z,  DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()

            print("Step-3")
############## STEP-3 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-4")
############## STEP-4 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10,"filter")
            del_stc_stream()
    
            print("Step-5")
############## STEP-5 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag)
            del_stc_stream()

            print("Step-6")
############## STEP-6 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag, vlan_y, ctag)
            del_stc_stream()

            print("Step-7")
############## STEP-7 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-8")
############## STEP-8 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()
    
            print("Step-9")
############## STEP-9 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()
    
            print("Step-10")
############## STEP-10 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()

            print("Step-11")
############## STEP-11 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()
    
            print("Step-12")
############## STEP-12 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_a, stag, vlan_y, ctag)
            del_stc_stream()

            print("Step-13")
############## STEP-13 ###################################################################
            config_port_type("s-port", DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-14")
############## STEP-14 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()
    
            print("Step-15")
############## STEP-15 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-16")
############## STEP-16 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, filter)
            del_stc_stream()

            print("Step-17")
############## STEP-17 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()

            print("Step-18")
############## STEP-18 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag, vlan_y, stag)
            del_stc_stream()


    def test_lm_qt_l2_vlan_S_port_ingress_filtering_disabled_enabled_acceptable_frame_all(self, **kwargs):

        '''
         Description
         ===========
         Verify that the port-type S-port, acceptable frame is all and traffic is forwarded to respective ports based on VLAN configurations.

         Test Steps
         =========
         1.  [Action, DUT] Configure ports P1-1-P1-4 to the member of VLAN X and VLAN Y
         2.  [Verify, DUT] Verify that the configurations are reflected to the device
         3.  [Action, DUT] Configure ports P1-1 port-type to S-port
         4.  [Verify, DUT] Verify that the configurations are reflected to the device
         5.  [Action, DUT] Configure PVID at ingress port P1-1 to VLAN Y
         6.  [Verify, DUT] Verify that the configurations are reflected to the device
         7.  [Action, DUT] Configure acceptable frame to all for ports P1-1
         8.  Clear statistics for ports P1-1-P1-4, before test scenarios
         9.  Clear MAC address table, before test scenarios
         10. Execute test steps mentioned with below combinations
         11. Perform the test on different ports as ingress and egress ports as stated in the table below.
         ----

         +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         | S.No. | Ingress-Filter | Port-type-@egress | VLAN-Untagged | Traffic sent  | MAC learning | Result  |       Expected traffic @egress                                                         |
         + ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         |  1    | Enable/Disable | S-port P1-2-P1-4  |       Y       | Untagged      | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  2    | Enable/Disable | S-port P1-2-P1-4  |       Z       | Untagged      | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 of VLAN Y                                                            |
         |  3    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 8100 & VLAN X | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 of VLAN X                                                            |
         |  4    | Enable/Disable | S-port P1-2-P1-4  |       X       | 8100 & VLAN X | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 8100 VLAN X and outer tag TPID 88a8 and VLAN Y        |
         |  5    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN X | VLAN X       | Forward |  Tagged-TPID 88a8 of VLAN X                                                            |
         |  6    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN X | VLAN X       | Forward |  Untagged                                                                              |
         |  7    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN 0 | VLAN Y(PVID) | Forward |  Untagged (Aware port classify a priority-tagged frame to the PVID)                    |
         |  8    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 8100 & VLAN 0 | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN Y                                                           |
         |  9    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN 0 | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  10   | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN 0 | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN Y                                                           |
         |  11   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN A | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN A                                                           |
         |  12A  | Disable        | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN A | VLAN A       | Filter  |  No traffic                                                                            |
         |  12B  | Enable         | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN A | No Learning  | Filter  |  No traffic                                                                            |
         |  13   | Enable/Disable | C-port P1-2-P1-4  |       Y       | Untagged      | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  14   | Enable/Disable | C-port P1-2-P1-4  |       Z       | Untagged      | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 and VLAN Y                                                           |
         |  15   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 8100 & VLAN X | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 and VLAN X                                                           |
         |  16   | Enable/Disable | C-port P1-2-P1-4  |       X       | 8100 & VLAN X | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 8100 VLAN X and outer tag TPID 88a8 and VLAN Y        |
         |  17   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN Y | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  18   | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN Y | VLAN Y(PVID) | Forward |  Tagged- TPID 8100 and VLAN Y                                                          |
         +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
        ----

         '''
        vlan_initial_config()
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        config_vlan_transmitted(1,  DutPorts_1[1])
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        create_vlan(vlan_y,DutPorts_1,"POST_CMD")
        create_vlan(vlan_z,DutPorts_1,"POST_CMD")
        config_port_type("s-port", DutPorts_1[0])
        config_pvid(vlan_y, DutPorts_1[0])
        ingress_filter = ["enabled", "disabled"]
        for ingress_filter_rule in ingress_filter:
            if ingress_filter_rule == "enabled":
                config_port_type("s-port", DutPorts_1[1])
                config_ingrees_filter("enable", DutPorts_1[0])

            elif ingress_filter_rule == "disabled":
                config_vlan_transmitted(vlan_x, DutPorts_1[1])
                config_port_type("s-port", DutPorts_1[1])
                config_ingrees_filter("disable", DutPorts_1[0])

            print("Step-1")
############## STEP-1 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-2")
############## STEP-2 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1])
            config_vlan_transmitted(vlan_z,  DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()

            print("Step-3")
############## STEP-3 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
            del_stc_stream()

            print("Step-4")
############## STEP-4 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag, vlan_y, stag)
            del_stc_stream()

            print("Step-5")
############## STEP-5 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag)
            del_stc_stream()

            print("Step-6")
############## STEP-6 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-7")
############## STEP-7 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-8")
############## STEP-8 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()

            print("Step-9")
############## STEP-9 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()
    
            print("Step-10")
############## STEP-10 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()
    
            print("Step-11")
############## STEP-11 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_a, ctag)
            del_stc_stream()

            print("Step-12")
############## STEP-12 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            if ingress_filter_rule == "enabled":
                vfy_fdb_entry()
            elif ingress_filter_rule == "enabled":
                vfy_fdb_entry(vlan_a, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-13")
############## STEP-13 ###################################################################
            config_port_type("c-port", DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-14")
############## STEP-14 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()

            print("Step-15")
############## STEP-15 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
            del_stc_stream()

            print("Step-16")
############## STEP-16 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag, vlan_y, ctag)
            del_stc_stream()

            print("Step-17")
############## STEP-17 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-18")
############## STEP-18 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()


    def test_lm_qt_l2_vlan_S_port_ingress_filtering_disabled_enabled_acceptable_frame_vlan_tagged(self, **kwargs):

        '''
         Description
         ===========
         Verify that the port-type is S-port, acceptable frame is VLAN-Tagged and traffic is forwarded to respective ports based on VLAN configurations.

         Test Steps
         =========
         1.  [Action, DUT] Configure ports P1-1-P1-4 to the member of VLAN X and VLAN Y
         2.  [Verify, DUT] Verify that the configurations are reflected to the device
         3.  [Action, DUT] Configure ingress port P1-1 to port-type to S-port
         4.  [Verify, DUT] Verify that the configurations are reflected to the device
         5.  [Action, DUT] Configure PVID at ingress port P1-1 to VLAN Y
         6.  [Verify, DUT] Verify that the configurations are reflected to the device
         7.  [Action, DUT] Configure acceptable frame to Vlan-Tagged for ports P1-1
         8.  Clear statistics for ports P1-1-P1-4, before test scenarios
         9.  Clear MAC address table, before test scenarios
         10. Execute test steps mentioned with below combinations
         11. Perform the test on different ports as ingress and egress ports as stated in the table below.
         ----

         +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         | S.No. | Ingress-Filter | Port-type-@egress | VLAN-Untagged | Traffic sent  | MAC learning | Result  |       Expected traffic @egress                                                         |
         + ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         |  1    | Enable/Disable | S-port P1-2-P1-4  |       Y       | Untagged      | No Learning  | Filter  |  No traffic                                                                            |
         |  2    | Enable/Disable | S-port P1-2-P1-4  |       Z       | Untagged      | No Learning  | Filter  |  No traffic                                                                            |
         |  3    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 8100 & VLAN X | No Learning  | Filter  |  No traffic                                                                            |
         |  4    | Enable/Disable | S-port P1-2-P1-4  |       X       | 8100 & VLAN X | No Learning  | Filter  |  No traffic                                                                            |
         |  5    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN X | VLAN X       | Forward |  Tagged-TPID 88a8 of VLAN X                                                            |
         |  6    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN X | VLAN X       | Forward |  Untagged                                                                              |
         |  7    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN 0 | No Learning  | Filter  |  No traffic                                                                            |
         |  8    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 8100 & VLAN 0 | No Learning  | Filter  |  No traffic                                                                            |
         |  9    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN 0 | No Learning  | Filter  |  No traffic                                                                            |
         |  10   | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN 0 | No Learning  | Filter  |  No traffic                                                                            |
         |  11   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN A | No Learning  | Filter  |  No traffic                                                                            |
         |  12   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN A | No Learning  | Filter  |  No traffic                                                                            |
         |  13   | Enable/Disable | C-port P1-2-P1-4  |       Y       | Untagged      | No Learning  | Filter  |  No traffic                                                                            |
         |  14   | Enable/Disable | C-port P1-2-P1-4  |       Z       | Untagged      | No Learning  | Filter  |  No traffic                                                                            |
         |  15   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 8100 & VLAN X | No Learning  | Filter  |  No Traffic                                                                            |
         |  16   | Enable/Disable | C-port P1-2-P1-4  |       X       | 8100 & VLAN X | No Learning  | Filter  |  No Traffic                                                                            |
         |  17   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN Y | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  18   | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN Y | VLAN Y(PVID) | Forward |  Tagged- TPID 8100 and VLAN Y                                                          |
         +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

        ----

        '''
        vlan_initial_config()
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        config_vlan_transmitted(1,  DutPorts_1[1])
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        create_vlan(vlan_y,DutPorts_1,"POST_CMD")
        create_vlan(vlan_z,DutPorts_1,"POST_CMD")
        config_port_type("s-port", DutPorts_1[0])
        config_pvid(vlan_y, DutPorts_1[0])
        config_port_type("s-port", DutPorts_1[1])
        config_acceptable_frame_typ("tag", DutPorts_1[0])
        ingress_filter = ["enabled", "disabled"]
        for ingress_filter_rule in ingress_filter:
            if ingress_filter_rule == "enabled":
                config_port_type("s-port", DutPorts_1[1])
                config_ingrees_filter("enable", DutPorts_1[0])

            elif ingress_filter_rule == "disabled":
                config_vlan_transmitted(vlan_x, DutPorts_1[1])
                config_port_type("s-port", DutPorts_1[1])
                config_ingrees_filter("disable", DutPorts_1[0])


            print("Step-1")
############## STEP-1 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-2")
############## STEP-2 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1])
            config_vlan_transmitted(vlan_z,  DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-3")
############## STEP-3 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-4")
############## STEP-4 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-5")
############## STEP-5 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag)
            del_stc_stream()

            print("Step-6")
############## STEP-6 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-7")
############## STEP-7 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-8")
############## STEP-8 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()
    
            print("Step-9")
############## STEP-9 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-10")
############## STEP-10 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-11")
############## STEP-11 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-12")
############## STEP-12 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-13")
############## STEP-13 ###################################################################
            config_port_type("c-port", DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-14")
############## STEP-14 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-15")
############## STEP-15 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()
    
            print("Step-16")
############## STEP-16 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1],10, "filter")
            del_stc_stream()

            print("Step-17")
############## STEP-17 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-18")
############## STEP-18 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()


    def test_lm_qt_l2_vlan_S_port_ingress_filtering_disabled_enabled_acceptable_frame_vlan_untagged(self, **kwargs):
        '''
         Description
         ===========
         Verify that the port-type is S-port, acceptable frame is untagged and priority tagged and traffic is forwarded to respective ports based on VLAN configurations.

         Test Steps
         =========
         1.  [Action, DUT] Configure ports P1-1-P1-4 to the member of VLAN X and VLAN Y
         2.  [Verify, DUT] Verify that the configurations are reflected to the device
         3.  [Action, DUT] Configure ingress port P1-1 port-type to S-port
         4.  [Verify, DUT] Verify that the configurations are reflected to the device
         5.  [Action, DUT] Configure PVID at ingress port P1-1 to VLAN Y
         6.  [Verify, DUT] Verify that the configurations are reflected to the device
         7.  [Action, DUT] Configure acceptable frame to untagged for ports P1-1
         8.  Clear statistics for ports P1-1-P1-4, before test scenarios
         9.  Clear MAC address table, before test scenarios
         10. Execute test steps mentioned with below combinations
         11. Perform the test on different ports as ingress and egress ports as stated in the table below.
         ----

         +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         | S.No. | Ingress-Filter | Port-type-@egress | VLAN-Untagged | Traffic sent  | MAC learning | Result  |       Expected traffic @egress                                                         |
         + ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         |  1    | Enable/Disable | S-port P1-2-P1-4  |       Y       | Untagged      | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  2    | Enable/Disable | S-port P1-2-P1-4  |       Z       | Untagged      | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 of VLAN Y                                                            |
         |  3    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 8100 & VLAN X | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 of VLAN X                                                            |
         |  4    | Enable/Disable | S-port P1-2-P1-4  |       X       | 8100 & VLAN X | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 8100 VLAN X and outer tag TPID 88a8 and VLAN Y        |
         |  5    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN X | No Learning  | Filter  |  No traffic                                                                            |
         |  6    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN X | No Learning  | Filter  |  No traffic                                                                            |
         |  7    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN 0 | VLAN Y(PVID) | Forward |  Untagged (Aware port classify a priority-tagged frame to the PVID)                    |
         |  8    | Enable/Disable | S-port P1-2-P1-4  |       Z       | 8100 & VLAN 0 | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN Y                                                           |
         |  9    | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN 0 | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  10   | Enable/Disable | S-port P1-2-P1-4  |       Z       | 88a8 & VLAN 0 | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN Y                                                           |
         |  11   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 8100 & VLAN A | VLAN Y(PVID) | Forward |  Tagged-TPID 88a8 and VLAN A                                                           |
         |  12   | Enable/Disable | S-port P1-2-P1-4  |       Y       | 88a8 & VLAN A | No Learning  | Filter  |  No traffic                                                                            |
         |  13   | Enable/Disable | C-port P1-2-P1-4  |       Y       | Untagged      | VLAN Y(PVID) | Forward |  Untagged                                                                              |
         |  14   | Enable/Disable | C-port P1-2-P1-4  |       Z       | Untagged      | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 and VLAN Y                                                           |
         |  15   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 8100 & VLAN X | VLAN Y(PVID) | Forward |  Tagged-TPID 8100 and VLAN X                                                           |
         |  16   | Enable/Disable | C-port P1-2-P1-4  |       X       | 8100 & VLAN X | VLAN Y(PVID) | Forward |  Double tagged of inner tag TPID 8100 VLAN X and outer tag TPID 88a8 and VLAN Y        |
         |  17   | Enable/Disable | C-port P1-2-P1-4  |       Y       | 88a8 & VLAN Y | No Learning  | Filter  |  No traffic                                                                            |
         |  18   | Enable/Disable | C-port P1-2-P1-4  |       Z       | 88a8 & VLAN Y | No Learning  | Filter  |  No traffic                                                                            |
         +----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         ----

         '''
        vlan_initial_config()
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        config_vlan_transmitted(1,  DutPorts_1[1])
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        create_vlan(vlan_y,DutPorts_1,"POST_CMD")
        create_vlan(vlan_z,DutPorts_1,"POST_CMD")
        config_port_type("s-port", DutPorts_1[0])
        config_pvid(vlan_y, DutPorts_1[0])
        config_port_type("s-port", DutPorts_1[1])
        config_acceptable_frame_typ("untag", DutPorts_1[0])
        ingress_filter = ["enabled", "disabled"]
        for ingress_filter_rule in ingress_filter:
            if ingress_filter_rule == "enabled":
                config_port_type("s-port", DutPorts_1[1])
                config_ingrees_filter("enable", DutPorts_1[0])

            elif ingress_filter_rule == "disabled":
                config_vlan_transmitted(vlan_x, DutPorts_1[1])
                config_port_type("s-port", DutPorts_1[1])
                config_ingrees_filter("disable", DutPorts_1[0])

            print("Step-1")
############## STEP-1 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()

            print("Step-2")
############## STEP-2 ###################################################################
            config_vlan_transmitted(vlan_y,DutPorts_1[1])
            config_vlan_transmitted(vlan_z,  DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()

            print("Step-3")
############## STEP-3 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
            del_stc_stream()

            print("Step-4")
############## STEP-4 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag, vlan_y, stag)
            del_stc_stream()

            print("Step-5")
############## STEP-5 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-6")
############## STEP-6 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_x, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-7")
############## STEP-7 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()
    
            print("Step-8")
############## STEP-8 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()

            print("Step-9")
############## STEP-9 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()
    
            print("Step-10")
############## STEP-10 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, 0, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, stag)
            del_stc_stream()

            print("Step-11")
############## STEP-11 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_a, ctag)
            del_stc_stream()

            print("Step-12")
############## STEP-12 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac,  1, vlan_a, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-13")
############## STEP-13 ###################################################################
            config_port_type("c-port", DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt)
            del_stc_stream()
    
            print("Step-14")
############## STEP-14 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
            del_stc_stream()

            print("Step-15")
############## STEP-15 ###################################################################
            config_vlan_transmitted(vlan_z, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
            del_stc_stream()
    
            print("Step-16")
############## STEP-16 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(vlan_y, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
            vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag, vlan_y, ctag)
            del_stc_stream()

            print("Step-17")
############## STEP-17 ###################################################################
            config_vlan_transmitted(vlan_x, DutPorts_1[1])
            config_vlan_transmitted(vlan_y, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            print("Step-18")
############## STEP-18 ###################################################################
            config_vlan_transmitted(vlan_y, DutPorts_1[1])
            config_vlan_transmitted(vlan_x, DutPorts_1[1],"untag")
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, 1, vlan_y, priority, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry()
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()


    def test_lm_qt_l2_vlan_unaware_port(self, **kwargs):
       '''
         Description
         ===========
         Verify the unaware port-type functionality with traffic forwarding to respective ports based on VLAN configurations.

         Test Steps
         =========
         1.  [Action, DUT] Configure ports P1-1-P1-4 to the member of VLAN X
         2.  [Verify, DUT] Verify that the configurations are reflected to the device
         3.  [Verify, DUT] Verify that the by default port-type is unaware on ingress port P1-1
         4.  [Verify, DUT] Verify that the by default PVID on port P1-1 - P1-4 is 1
         5.  Clear statistics for ports P1-1-P1-4, before test scenarios
         6.  Clear MAC address table, before test scenarios
         7.  Execute test steps mentioned with below combinations
         8.  Perform the test on different ports as ingress and egress ports as stated in the table below.
         ----
         +-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         | S.No. | Port-type-egress |VLAN-Untag| Allowed Vlan @egress|  Traffic sent      | MAC learning   | Result    |  Expected traffic @egress                                                   |
         +-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         |  1    | C-Port P1-2-P1-4 |     1    |        X,1          |   Untagged         |  VLAN 1(PVID)  | Forward   | Untagged                                                                    |
         |  2    | C-Port P1-2-P1-4 |     Z    |        X,1          |   Untagged         |  VLAN 1(PVID)  | Forward   | Tagged-TPID 8100 VLAN 1                                                     |
         |  3    | C-Port P1-2-P1-4 |     1    |        X,1          |  8100 VLAN X       |  VLAN 1(PVID)  | Forward   | Tagged-TPID 8100 VLAN X                                                     |
         |  4    | C-Port P1-2-P1-4 |     Z    |        X,1          |  8100 VLAN X       |  VLAN 1(PVID)  | Forward   | Double tagged of inner tag TPID 8100 VLAN X and outer tag TPID 8100 VLAN 1  |
         |  5    | C-Port P1-2-P1-4 |     1    |        X,1          |  8100 VLAN A       |  VLAN 1(PVID)  | Forward   | Tagged-TPID 8100 VLAN A                                                     |
         |  6    | C-Port P1-2-P1-4 |     1    |        X,1          |  88a8 VLAN X       |  VLAN 1(PVID)  | Forward   | Tagged-  TPID 88a8 VLAN X                                                   |
         |  7    | C-Port P1-2-P1-4 |     Z    |        X,1          |  88a8 VLAN X       |  VLAN 1(PVID)  | Forward   | Double tagged of inner tag TPID 88a8 VLAN X and outer tag TPID 8100 VLAN 1  |
         |  8    | C-Port P1-2-P1-4 |     1    |        X,1          |  8100 VLAN 0       |  VLAN 1(PVID)  | Forward   | Untagged                                                                    |
         |  9    | C-Port P1-2-P1-4 |     Z    |        X,1          |  8100 VLAN 0       |  VLAN 1(PVID)  | Forward   | Tagged-TPID 8100 VLAN 1                                                     |
         |  10   | C-Port P1-2-P1-4 |     1    |        X,1          |  88a8 VLAN 0       |  VLAN 1(PVID)  | Forward   | Untagged                                                                    |
         |  11   | C-Port P1-2-P1-4 |     Z    |        X,1          |  88a8 VLAN 0       |  VLAN 1(PVID)  | Forward   | Tagged-TPID 8100 VLAN 1                                                     |
         |  12   | S-Port P1-2-P1-4 |     1    |        X,1          |   Untagged         |  VLAN 1(PVID)  | Forward   | Untagged                                                                    |
         |  13   | S-Port P1-2-P1-4 |     Z    |        X,1          |   Untagged         |  VLAN 1(PVID)  | Forward   | Tagged-TPID 88a8 VLAN 1                                                     |
         |  14   | S-Port P1-2-P1-4 |     1    |        X,1          |  8100 VLAN X       |  VLAN 1(PVID)  | Forward   | Tagged-TPID 8100 VLAN X                                                     |
         |  15   | S-Port P1-2-P1-4 |     Z    |        X,1          |  8100 VLAN X       |  VLAN 1(PVID)  | Forward   | Double tagged of inner tag TPID 8100 VLAN X and outer tag TPID 88a8 VLAN 1  |
         |  16   | S-Port P1-2-P1-4 |     1    |        X,1          |  88a8 VLAN A       |  VLAN 1(PVID)  | Forward   | Tagged-TPID 88a8 VLAN A                                                     |
         |  17   | S-Port P1-2-P1-4 |     1    |        X,1          |  88a8 VLAN X       |  VLAN 1(PVID)  | Forward   | Tagged-TPID 88a8 VLAN X                                                     |
         |  18   | S-Port P1-2-P1-4 |     Z    |        X,1          |  88a8 VLAN X       |  VLAN 1(PVID)  | Forward   | Double tagged of inner tag TPID 88a8 VLAN X and outer tag TPID 88a8 VLAN 1  |
         |  19   | S-Port P1-2-P1-4 |     1    |        X,1          |  8100 VLAN 0       |  VLAN 1(PVID)  | Forward   | Untagged                                                                    |
         |  20   | S-Port P1-2-P1-4 |     Z    |        X,1          |  88a8 VLAN 0       |  VLAN 1(PVID)  | Forward   | Tagged-TPID 88a8 of VLAN 1                                                  |
         |  21   | C/S-Port/Unaware |     Z    |        X            |Untag/Tag(8100,88a8)|  VLAN 1(PVID)  | Dropped   | No Traffic (As egress port is not part of PVID)                             |
         +-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
         ----

         '''
        vlan_initial_config()
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        create_vlan(vlan_z,DutPorts_1,"POST_CMD")
        config_port_type("c-port", DutPorts_1[1])

        print("Step-1")
############## STEP-1 ###################################################################
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt)
        del_stc_stream()

        print("Step-2")
############## STEP-2 ###################################################################
        config_vlan_transmitted(1,DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, 1, ctag)
        del_stc_stream()

        print("Step-3")
############## STEP-3 ###################################################################
        config_vlan_transmitted(vlan_z,DutPorts_1[1])
        config_vlan_transmitted(1,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
        del_stc_stream()

        print("Step-4")
############## STEP-4 ###################################################################
        config_vlan_transmitted(1,DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag, 1, ctag)
        del_stc_stream()

        print("Step-5")
############## STEP-5 ###################################################################
        config_vlan_transmitted(vlan_z,DutPorts_1[1])
        config_vlan_transmitted(1,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_a, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_a, ctag)
        del_stc_stream()


        print("Step-6")
############## STEP-6 ###################################################################
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, stag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag)
        del_stc_stream()

        print("Step-7")
############## STEP-7 ###################################################################
        config_vlan_transmitted(1,DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, stag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag, 1, ctag)
        del_stc_stream()

        print("Step-8")
############## STEP-8 ###################################################################
        config_vlan_transmitted(vlan_z,DutPorts_1[1])
        config_vlan_transmitted(1,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, 0, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt)
        del_stc_stream()

        print("Step-9")
############## STEP-9 ###################################################################
        config_vlan_transmitted(1,DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, 0, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, 1, ctag)
        del_stc_stream()

        print("Step-10")
############## STEP-10 ###################################################################
        config_vlan_transmitted(vlan_z,DutPorts_1[1])
        config_vlan_transmitted(1,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, 0, priority, stag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt)
        del_stc_stream()

        print("Step-11")
############## STEP-11 ###################################################################
        config_vlan_transmitted(1,DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, 0, priority, stag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, 1, ctag)
        del_stc_stream()

        print("Step-12")
############## STEP-12 ###################################################################
        config_port_type("s-port", DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1])
        config_vlan_transmitted(1,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt)
        del_stc_stream()

        print("Step-13")
############## STEP-13 ###################################################################
        config_vlan_transmitted(1,DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, 1, stag)
        del_stc_stream()

        print("Step-14")
############## STEP-14 ###################################################################
        config_vlan_transmitted(vlan_z,DutPorts_1[1])
        config_vlan_transmitted(1,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
        del_stc_stream()

        print("Step-15")
############## STEP-15 ###################################################################
        config_vlan_transmitted(1,DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag, 1, stag)
        del_stc_stream()

        print("Step-16")
############## STEP-16 ###################################################################
        config_vlan_transmitted(vlan_z,DutPorts_1[1])
        config_vlan_transmitted(1,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_a, priority, stag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_a, stag)
        del_stc_stream()

        print("Step-17")
############## STEP-17 ###################################################################
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, stag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag)
        del_stc_stream()

        print("Step-18")
############## STEP-18 (need to run to check)###################################################################
        config_vlan_transmitted(1,DutPorts_1[1])
        config_vlan_transmitted(vlan_z,DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, vlan_x, priority, stag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, stag, 1, stag)
        del_stc_stream()

        print("Step-19")
############## STEP-19 ###################################################################
        config_vlan_transmitted(vlan_z, DutPorts_1[1])
        config_vlan_transmitted(1, DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, 0, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt)
        del_stc_stream()

        print("Step-20")
############## STEP-20 ###################################################################
        config_vlan_transmitted(1, DutPorts_1[1])
        config_vlan_transmitted(vlan_z, DutPorts_1[1],"untag")
        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac, dmac, 1, 0, priority, stag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(1, smac, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_vlan_capt_pkt(pkt_capt, 1, stag)
        del_stc_stream()

        print("Step-21")
############## STEP-21 ###################################################################
        port_associate_dissociate(1, DutPorts_1[1], "dissociate")
        port_type = ["s-port", "c-port", "unaware"]
        for port_type_role in port_type:
            if port_type_role == "c-port":
                config_port_type("c-port", DutPorts_1[1])
            elif port_type_role == "s-port":
                config_port_type("s-port", DutPorts_1[1])
            elif port_type_role == "unaware":
                config_port_type("unaware", DutPorts_1[1])

            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(1, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()
    
            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, vlan_x, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(1, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, vlan_a, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(1, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, vlan_x, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(1, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, vlan_a, stag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(1, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()

            clear_port_counter(DutPorts_1)
            del_fdb_table_entry()
            smac, dmac = create_ports(DutPorts_1[0],DutPorts_1[1])
            create_traffic(smac, dmac, vlan_x, ctag)
            pkt_capt=send_traffic("burst", 10)
            vfy_fdb_entry(1, smac, DutPorts_1[0])
            vfy_port_counters(DutPorts_1[0],DutPorts_1[1], 10, "filter")
            del_stc_stream()


    def test_lm_qt_l2_vlan_leakage(self, **kwargs):
        '''
         Description
         ===========
         Verify that there is no leakage in the traffic, when different ports are configured to overlapping VLAN’s

         Test Steps
         =========
         1.  [Action, DUT] Configure ports P1-1, P1-2 and P1-3 as members of VLAN X
         2.  [Verify, DUT] Verify that ports are members of the VLAN X
         3.  [Action, DUT] Configure ports P1-2, P1-3 and P1-4 as members of VLAN Y
         4.  [Verify, DUT] Verify that ports are members of the VLAN Y
         5.  [Action, DUT] Configure ports P1-1, P1-3 and P1-4 as members of VLAN Z
         6.  [Verify, DUT] Verify that ports are members of the VLAN Z
         7.  [Action, DUT] Configure ports P1-1, P1-2 and P1-4 as members of VLAN A
         8.  [Verify, DUT] Verify that ports are members of the VLAN A
         - Tagged traffic to ports:
         9.  [Action, Tester] From tester port T1-1 send tagged frame with VLAN X
         10. [Verify, DUT] Verify that tagged traffic with VLAN X is received at the port P1-2, P1-3
         11. [Action, Tester] From tester port T1-2 send tagged frame with VLAN Y
         12. [Verify, DUT] Verify that tagged traffic with VLAN Y is received at the port P1-3, P1-4
         13. [Action, Tester] From tester port T1-3 send tagged frame with VLAN Z
         14. [Verify, DUT] Verify that tagged traffic with VLAN Z is received at the port P1-1, P1-4
         15. [Action, Tester] From tester port T1-4 send tagged frame with VLAN A
         16. [Verify, DUT] Verify that tagged traffic with VLAN A is received at the port P1-1, P1-2
         17. [Verify, DUT] Verify that the counters are updated, and the MAC entry is updated with the proper port and VLAN ID in all the above traffic scenarios
         - Removing few ports from VLAN Membership and traffic forwarding:
         18. [Action, DUT] Remove port P1-1 from VLAN X membership
         19. [Verify, DUT] Verify that port P1-1 is removed from VLAN X membership
         20. [Verify, DUT] Verify that only ports P1-2 and P1-3 are members of VLAN X
         21. [Action, DUT] Remove port P1-3 from VLAN Z membership
         22. [Verify, DUT] Verify that port P1-3 is removed from VLAN Z membership
         23. [Verify, DUT] Verify that only ports P1-1 and P1-4 are members of VLAN Z
         24. [Action, Tester] Send tagged VLAN Z traffic from tester port T1-4
         25. [Verify, DUT] Verify that only port P1-1 receives the traffic
         26. [Verify, DUT] Verify that the counters are updated, and the MAC entry is updated with the proper port and VLAN ID in all the above traffic scenarios
         - Adding few ports from VLAN Membership and traffic forwarding:
         27. [Action, DUT] Add port P1-4 from VLAN X membership
         28. [Verify, DUT] Verify that port P1-4 is added from VLAN X membership
         29. [Verify, DUT] Verify that ports P1-2, 3, 4 are members of VLAN X
         30. [Action, Tester] Send tagged VLAN X traffic from tester port T1-4
         31. [Verify, DUT] Verify that ports P1-2 and 3 receives the traffic
         32. [Action, DUT] Add port P1-2 from VLAN Z membership
         33. [Verify, DUT] Verify that port P1-2 is added from VLAN Z membership
         34. [Verify, DUT] Verify that ports P1-1, 2, 4 are members of VLAN Z
         35. [Action, Tester] Send tagged VLAN Z traffic from tester port T1-2
         36. [Verify, DUT] Verify that ports P1-1 and 4 receives the traffic
         37. [Verify, DUT] Verify that the counters are updated, and the MAC entry is updated with the proper port and VLAN ID in all the above traffic scenarios

         '''
        vlan_initial_config(DutPorts_1)
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        for ports in DutPorts_1:
            config_port_type("c-port", ports)
        create_vlan(vlan_x,DutPorts_1[0:3],"POST_CMD")
        create_vlan(vlan_y,DutPorts_1[1:4],"POST_CMD")
        DutPort_vlan_z = [DutPorts_1[0], DutPorts_1[2], DutPorts_1[3]]
        create_vlan(vlan_z,DutPort_vlan_z,"POST_CMD")
        DutPort_vlan_a = [DutPorts_1[0], DutPorts_1[1], DutPorts_1[3]]
        create_vlan(vlan_a,DutPort_vlan_a,"POST_CMD")

        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac_x, dmac_x = create_ports(DutPorts_1[0],DutPorts_1[1])
        create_traffic(smac_x, dmac_x,  1, vlan_x, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(vlan_x, smac_x, DutPorts_1[0])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[1])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[2])
        vfy_port_counters(DutPorts_1[0],DutPorts_1[3],10, "not_received")
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
        del_stc_stream()

        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac_y, dmac_y = create_ports(DutPorts_1[1],DutPorts_1[2])
        create_traffic(smac_y, dmac_y, 1, vlan_y, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(vlan_y, smac_y, DutPorts_1[1])
        vfy_port_counters(DutPorts_1[1],DutPorts_1[0], 10, "not_received")
        vfy_port_counters(DutPorts_1[1],DutPorts_1[2])
        vfy_port_counters(DutPorts_1[1],DutPorts_1[3])
        vfy_vlan_capt_pkt(pkt_capt, vlan_y, ctag)
        del_stc_stream()


        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac_z, dmac_z = create_ports(DutPorts_1[2],DutPorts_1[3])
        create_traffic(smac_z, dmac_z, 1, vlan_z, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(vlan_z, smac_z, DutPorts_1[2])
        vfy_port_counters(DutPorts_1[2],DutPorts_1[0])
        vfy_port_counters(DutPorts_1[2],DutPorts_1[1], 10, "not_received")
        vfy_port_counters(DutPorts_1[2],DutPorts_1[3])
        vfy_vlan_capt_pkt(pkt_capt, vlan_z, ctag)
        del_stc_stream()

        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac_a, dmac_a = create_ports(DutPorts_1[3],DutPorts_1[0])
        create_traffic(smac_a, dmac_a, 1, vlan_a, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(vlan_a, smac_a, DutPorts_1[3])
        vfy_port_counters(DutPorts_1[3],DutPorts_1[0])
        vfy_port_counters(DutPorts_1[3],DutPorts_1[1])
        vfy_port_counters(DutPorts_1[3],DutPorts_1[2], 10, "not_received")
        vfy_vlan_capt_pkt(pkt_capt, vlan_a, ctag)
        del_stc_stream()

        port_associate_dissociate(vlan_x, DutPorts_1[0], "dissociate")
        port_associate_dissociate(vlan_z, DutPorts_1[2], "dissociate")

        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac_z, dmac_z = create_ports(DutPorts_1[3],DutPorts_1[0])
        create_traffic(smac_z, dmac_z, 1, vlan_z, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(vlan_z, smac_z, DutPorts_1[3])
        vfy_port_counters(DutPorts_1[3],DutPorts_1[0])
        vfy_port_counters(DutPorts_1[3],DutPorts_1[1], 10, "not_received")
        vfy_port_counters(DutPorts_1[3],DutPorts_1[2], 10, "not_received")
        vfy_vlan_capt_pkt(pkt_capt, vlan_z, ctag)
        del_stc_stream()

        port_associate_dissociate(vlan_x, DutPorts_1[3], "associate")

        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac_x, dmac_x = create_ports(DutPorts_1[3],DutPorts_1[1])
        create_traffic(smac_x, dmac_x, 1, vlan_x, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(vlan_x, smac_x, DutPorts_1[3])
        vfy_port_counters(DutPorts_1[3],DutPorts_1[0], 10, "not_received")
        vfy_port_counters(DutPorts_1[3],DutPorts_1[1])
        vfy_port_counters(DutPorts_1[3],DutPorts_1[2])
        vfy_vlan_capt_pkt(pkt_capt, vlan_x, ctag)
        del_stc_stream()

        port_associate_dissociate(vlan_z, DutPorts_1[1], "associate")

        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac_z, dmac_z = create_ports(DutPorts_1[1],DutPorts_1[0])
        create_traffic(smac_z, dmac_z, 1, vlan_z, priority, ctag)
        pkt_capt=send_traffic("burst", 10)
        vfy_fdb_entry(vlan_z, smac_z, DutPorts_1[1])
        vfy_port_counters(DutPorts_1[1],DutPorts_1[0])
        vfy_port_counters(DutPorts_1[1],DutPorts_1[2], 10, "not_received")
        vfy_port_counters(DutPorts_1[1],DutPorts_1[3])
        vfy_vlan_capt_pkt(pkt_capt, vlan_z, ctag)
        del_stc_stream()



    def test_lm_qt_l2_vlan_tagged_traffic_when_port_enabled_disabled(self, **kwargs):
        '''
         Description
         ===========
         Verify that the Gate Control List works properly when it is configured to the Max supported entries

         Test Steps
         =========
         1.  [Action, DUT] Create VLAN X and configure ports P1-1-P1-4 to be members of VLAN X
         2.  [Verify, DUT] Verify that the ports P1-1-P1-4 are members of VLAN X
         3.  [Action, Tester] Send continuous tagged frames into port T1-1 with VID X and verify that ports P1-2-P1-4 receive the tagged frames
         4.  [Action, DUT] Disable Port P1-2 in the DUT
         5.  [Verify, DUT] Verify that port P1-2 is disabled and the status is updated
         6.  [Verify, DUT] Verify that traffic is forwarded to ports P1-3, P1-4 and not to port P1-2
         7.  [Action, DUT] Enable Port P1-2 in the device
         8.  [Verify, DUT] Verify that port P1-2 is UP and the status is updated
         9.  [Verify, DUT] Verify that traffic is forwarded and received by ports P1-2-P1-4
         10.  [Action, DUT] Disable Port P1-3 in the DUT
         11.  [Verify, DUT] Verify that port P1-3 is disabled, and the status is updated
         12.  [Verify, DUT] Verify that traffic is forwarded to ports P1-2, P1-4 and not to port P1-3
         13.  [Action, DUT] Enable Port P1-3 in the device
         14.  [Verify, DUT] Verify that port P1-3 is UP, and the status is updated
         15.  [Verify, DUT] Verify that traffic is forwarded and received by ports P1-2-P1-4

         '''
        vlan_initial_config(DutPorts_1)
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        for ports in DutPorts_1:
            config_port_type("c-port", ports)

        clear_port_counter(DutPorts_1)
        del_fdb_table_entry()
        smac, dmac_x = create_ports(DutPorts_1[0],DutPorts_1[2])
        create_traffic(smac, dmac_x, 1, vlan_x, priority, ctag)
        pkt_capt=send_traffic()
        vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])

        vfy_port_counters(DutPorts_1[0],DutPorts_1[1], "continuous")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[2], "continuous")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[3], "continuous")
        enable_disable_port(DutPorts_1[1], "disable")

        clear_port_counter(DutPorts_1)
        pkt_capt=send_traffic()
        vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])

        vfy_port_counters(DutPorts_1[0],DutPorts_1[1], "continuous", "not_received")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[2], "continuous")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[3], "continuous")
        enable_disable_port(DutPorts_1[1], "enable")

        clear_port_counter(DutPorts_1)
        pkt_capt=send_traffic()
        vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])

        vfy_port_counters(DutPorts_1[0],DutPorts_1[1], "continuous")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[2], "continuous")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[3], "continuous")

        enable_disable_port(DutPorts_1[2], "disable")

        clear_port_counter(DutPorts_1)
        pkt_capt=send_traffic()
        vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])

        vfy_port_counters(DutPorts_1[0],DutPorts_1[1], "continuous")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[2], "continuous", "not_received")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[3], "continuous")
        enable_disable_port(DutPorts_1[2], "enable")

        clear_port_counter(DutPorts_1)
        pkt_capt=send_traffic()
        vfy_fdb_entry(vlan_x, smac, DutPorts_1[0])

        vfy_port_counters(DutPorts_1[0],DutPorts_1[1], "continuous")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[2], "continuous")
        vfy_port_counters(DutPorts_1[0],DutPorts_1[3], "continuous")
        del_stc_stream()


    def test_lm_qt_l2_vlan_cfg(self, **kwargs):
        '''
         Description
         ===========
         Verify configurations of VLAN and verify configurations after multiple reset.

         Test Steps
         =========
         1. [Action, DUT] Reset device to restore default configurations.
         2. [Verify, DUT] Check the default configurations for VLAN
         3. [Action, DUT] Create configurations related to VLAN.
         4. [Action, DUT] Reboot the device without saving running-config.
         5. [Verify, DUT] Check that all the configurations done in step-3 are gone.
         6. [Action, DUT] Repeat step-3.
         7. [Action, DUT] Reboot the device with saving running-config.
         8. [Verify, DUT] Check that the previous configurations done in step-6 exist.
         9. [Action, DUT] Delete startup-configurations
         10. [Action, DUT] Reset device to restore default configurations.
         11. [Verify, DUT] Check that the configurations are gone.

         '''
        vfy_vlan_default_cfg(DutPorts_1)
        vlan_x,vlan_y,vlan_z,vlan_a,stag,ctag,priority = declare_vlan_variable()
        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        config_acceptable_frame_typ("untag", DutPorts_1[0])
        config_port_type("c-port", DutPorts_1[0])
        config_ingrees_filter("enable", DutPorts_1[0])
        put_exec(DATA['testcases']['common'],get_sid_value('SID_SYSTEM_RESTART'))
        vfy_vlan_default_cfg(DutPorts_1)

        create_vlan(vlan_x,DutPorts_1,"POST_CMD")
        config_acceptable_frame_typ("untag", DutPorts_1[0])
        config_port_type("c-port", DutPorts_1[0])
        config_ingrees_filter("enable", DutPorts_1[0])

        put_exec(DATA['testcases']['common'],get_sid_value('SID_SYSTEM_SAVE_CONFIG'))
        put_exec(DATA['testcases']['common'],get_sid_value('SID_SYSTEM_RESTART'))
        create_vlan(vlan_x,DutPorts_1,"POST_CMD", "verify")
        config_acceptable_frame_typ("untag", DutPorts_1[0], "verify")
        config_port_type("c-port", DutPorts_1[0], "verify")
        config_ingrees_filter("enable", DutPorts_1[0], "verify")

        put_exec("startup-config","",DEL_CMD,"",f"Deleting Start-up Config")
        put_exec(DATA['testcases']['common'],get_sid_value('SID_SYSTEM_RESTART'))
        vfy_vlan_default_cfg(DutPorts_1)

