from start_end import *
from lmstax import *
from setup_validation import *
from lmstax_return_codes import *


def create_ports(sport, dport):
    with allure.step("creating smb stream and random mac address"):
        stc_call(f'SMB::SmbCreate smb_1 {sport}')
        stc_call(f'SMB::SmbCreate smb_2 {dport}')
        stc_call('SMB::smb_1 SmbClearCounters')
        stc_call('SMB::smb_2 SmbClearCounters')
        mac = random.sample(range(10, 100), 2)
        global smac, dmac
        smac = "00-00-00-00-00-"+f"{mac[0]}"
        dmac = "00-00-00-00-00-"+f"{mac[1]}"
        return [smac, dmac]

def create_traffic(Smac, Dmac, tagged = 0, vlan = 1, Priority = 0, ether_type = 8100, SmbSetFrameLength = 1200, random=0):
    with allure.step(f"Traffic creation with smac-{Smac} dmac-{Dmac} vid-{vlan}"):
        print("trafiicccccccccccccccccc", vlan, Smac, Dmac, tagged, )
        stc_call(f'SMB::smb_1 SmbSetDmac {Dmac}')
        stc_call(f'SMB::smb_1 SmbSetSmac {Smac}')
        if random == 1:
            stc_call(f'SMB::smb_1 SmbSetRandomFrameSize 1')
            stc_call(f'SMB::smb_1 SmbSetMinRandomLength 64')
            stc_call(f'SMB::smb_1 SmbSetMaxRandomLength 1518')
        else:
            stc_call(f'SMB::smb_1 SmbSetFrameLength 1200')
        if tagged == 1:
            stc_call(f'SMB::smb_1 SmbSetVlan {vlan}')
            stc_call(f'SMB::smb_1 SmbSetVlanPrio {Priority}')
            stc_call(f'SMB::smb_1 SmbSetVlanTagId {ether_type}')
        stc_call(f'SMB::smb_1 SmbAddStream')
    
def send_traffic(traffic_type="", burst="1"):
    with allure.step(f"Sending {traffic_type} traffic"):
        stc.capt = {}
        stc_call(f'SMB::smb_2 SmbStartCapture')
        if traffic_type == "burst":
            stc_call(f'SMB::smb_1 SmbSetBurst {burst}')
            stc_call(f'SMB::smb_1 SmbRunBurst')
        else:
            stc_call(f'SMB::smb_1 SmbRunCont')
            time.sleep(5)
            stc_call(f'SMB::smb_1 SmbStop')
        stc_call("set capt_all [SMB::smb_2 SmbGetCapturedFrames 100]")
        stc_call("set capt [SMB::smb_2 SmbGetValue SmbCapture]")
        print("-------------------------------------------------------------")
#        print(stc.capt)
        return stc.capt

def del_stc_stream(stream_to_delete = "smb_1"):
    with allure.step(f"Deleting stc stream {stream_to_delete}"):
        stc_call('SMB::smb_1 SmbDeleteStream')

def vlan_initial_config(dutports=""):
    with allure.step("Initializing the setup for vlan"):
        for ports in DutPorts_BB_1:
            enable_disable_port(ports)
        if dutports == "":
            for ports in DutPorts_1[2:4]:
                enable_disable_port(ports) 
      
def vfy_vlan_default_cfg(dutports):
    with allure.step(f"Verifying Default configuration of port {dutports}"):
        time.sleep(2) 
        for i in dutports:
            get_exec(get_sid_value('SID_PORT_IN_FILTER'), f"\"{i}\"", f"Check if ingress-filtering is disabled by default on port{i}",FETCH_CMD, "default")
            validate_output(DATA_RES['SID_PORT_IN_FILTER']," == false", f"Error: Ingress-filtering is not disabled by default on port{i}")
            get_exec(get_sid_value('SID_PORT_FRAME_TYPE'), f"\"{i}\"", f"Check if acceptable frame type is all by default on port{i}",FETCH_CMD, "default")
            validate_output(DATA_RES['SID_PORT_FRAME_TYPE'], f" == admit-all-frames", f"Error: Acceptable frame type is not all by default on port{i}")
            get_exec(get_sid_value('SID_PORT_TYPE'), f"\"{i}\"", f"Check if Port type is unaware by default on port{i}", FETCH_CMD, "default")
            validate_output(DATA_RES['SID_PORT_TYPE'], f" == ieee802-dot1q-bridge:d-bridge-port", f"Error: Port type is not unaware by default on port{i}")
            get_exec(get_sid_value('SID_PORT_PVID'), f"\"{i}\"", f"Check if PVID is configured to VLAN 1 by default on port{i}", FETCH_CMD, "default")
            validate_output(DATA_RES['SID_PORT_PVID'], f"== {1}", f"Error: PVID is not VLAN 1 by default on port{i}")
    
def declare_vlan_variable():
    with allure.step("Declaring initial vlan variables"):
        vids = random.sample(range(2, 4096), 4)
        priority = random.randint(0, 7)
        vlan_x = vids[0]
        vlan_y = vids[1]
        vlan_z = vids[2]
        vlan_a = vids[3]
        stag = "88a8"
        ctag = "8100"
        return [vlan_x, vlan_y, vlan_z, vlan_a, stag, ctag, priority]
    
def create_vlan(vid, dutports, put_oper="", get_oper="FETCH_CMD", typ="static", vlan_transmit="tagged", criteria= "Creating_and_Verifying"):
    with allure.step(f"{criteria} vlan-{vid} on port-{dutports} using {put_oper} operation"):
        if get_oper == "FETCH_CMD":
            FETCH_KEY = IPTACH_BRIDGE_KEYS + ",0,"+f"\"{vid}\""
#            FETCH_KEY = IPTACH_BRIDGE_KEYS + ",0,"+f"{vid}"
#            KEY = IPTACH_BRIDGE_KEYS
        if put_oper == "POST_CMD" or "PUT_CMD":
            KEY = IPTACH_BRIDGE_KEYS 
    
        if criteria == "verify":
            get_exec(get_sid_value('SID_BBC_FDB_VRE'),f"{FETCH_KEY}",f"Checking vlan-{vid} configuration", FETCH_CMD)
            if validate_output(DATA_RES['SID_BBC_FDB_VRE'][0]['SID_BBC_FDB_VRE_VIDS'],f" == {vid}", f"Error:VLAN-{vid} not created"):
                for i in range(len(dutports)):
                    validate_output(DATA_RES['SID_BBC_FDB_VRE'][0]['SID_BBC_FDB_VRE_PMAP'][i]['SID_BBC_FDB_VRE_PMAP_PREF'],f" == {dutports[i]}", f"Error:VLAN-{vid} is not created on {dutports[i]}")
        else:
            VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_VIDS'] = f"{vid}"
            VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'] = []
            for port in dutports:
                VLAN_COMMON['vlan_creation']['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'].append({'SID_BBC_FDB_VRE_PMAP_PREF': port ,'SID_BBC_FDB_VRE_PMAP_SVRE': {'SID_BBC_FDB_VRE_PMAP_SVRE_VTX': "tagged"}})
            put_exec(VLAN_COMMON['vlan_creation'],get_sid_value('SID_BBC_FDB_VRE'),IPATCH_CMD,f"{KEY}",f"VLAN-{vid} creation",f"{put_oper}")
            get_exec(get_sid_value('SID_BBC_FDB_VRE'),f"{FETCH_KEY}",f"Checking vlan-{vid} configuration", FETCH_CMD)
            if validate_output(DATA_RES['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_VIDS'],f" == {vid}", f"Error:VLAN-{vid} not created"):
                validate_output(DATA_RES['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_TYPE'],f" == {typ}", f"Error: VLAN-{vid} added is not {typ}")
                for i in range(len(dutports)):
                    validate_output(DATA_RES['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'][i]['SID_BBC_FDB_VRE_PMAP_PREF'],f" == {dutports[i]}", f"Error:VLAN-{vid} is not created on {dutports[i]}")
                    validate_output(DATA_RES['SID_BBC_FDB_VRE']['SID_BBC_FDB_VRE_PMAP'][i]['SID_BBC_FDB_VRE_PMAP_SVRE']['SID_BBC_FDB_VRE_PMAP_SVRE_VTX'],f" == {vlan_transmit}", f"Error:Egress port-{dutports[i]} is not {vlan_transmit}")
                     
    
def del_VLAN_entry(vid):
    with allure.step(f"Deleting vlan-{vid} entry"):
        #KEY = BRIDGE_KEYS + ",i:0,"+f"s:{vid}"
        KEY = IPTACH_BRIDGE_KEYS + ",0,"+f"\"{vid}\""
        put_exec(VLAN_COMMON['vlan_creation'],get_sid_value('SID_BBC_FDB_VRE'),DEL_CMD,f"{KEY}",f"Deleting VLAN-{vid} from VLAN table")
        get_exec(get_sid_value('SID_BBC_FDB_VRE'),f"{KEY}",f"Checking vlan-{vid} configuration", FETCH_CMD)
        validate_output(DATA_RES['SID_BBC_FDB_VRE'],' == None', f"Error:VLAN-{vid} not deleted")
    
def config_port_type(prt_typ, dutport, criteria= "Creating_and_Verifying"):
    with allure.step(f"{criteria} port-type as {prt_typ} for port-{dutport}"):
        if prt_typ == "c-port":
            port_typ = "ieee802-dot1q-bridge:c-vlan-bridge-port"
        elif prt_typ == "s-port":
            port_typ = "ieee802-dot1q-bridge:custom-edge-port"
        else:
            port_typ = "ieee802-dot1q-bridge:d-bridge-port"
        if criteria == "verify":
            get_exec(get_sid_value('SID_PORT_TYPE'),f"\"{dutport}\"",f"Verifying port-type configuration", FETCH_CMD)
            validate_output(DATA_RES['SID_PORT_TYPE'], f" == {port_typ}", f"Error: port-type on port-{dutport}is not configured as {prt_typ}")
        else:
            VLAN_COMMON['port_type']['SID_PORT_TYPE'] = f"{port_typ}"
            put_exec(VLAN_COMMON['port_type'],get_sid_value('SID_PORT_TYPE'),IPATCH_CMD,f"\"{dutport}\"", f"Configuring port-type as {prt_typ} on port-{dutport}")
            get_exec(get_sid_value('SID_PORT_TYPE'),f"\"{dutport}\"",f"Verifying port-type configuration", FETCH_CMD)
            validate_output(DATA_RES['SID_PORT_TYPE'], f" == {port_typ}", f"Error: port-type on port-{dutport}is not configured as {prt_typ}")
    
    
def config_acceptable_frame_typ(frame_typ, dutport, criteria= "Creating_and_Verifying"):
    with allure.step(f"{criteria} frame-type as {frame_typ} for port-{dutport}"):
        if frame_typ == "all":
            frame_type = "admit-all-frames"
        elif frame_typ == "tag":
            frame_type = "admit-only-VLAN-tagged-frames"
        else:
            frame_type = 1
        if criteria == "admit-only-untagged-and-priority-tagged":
            get_exec(get_sid_value('SID_PORT_FRAME_TYPE'),f"\"{dutport}\"",f"Verifying frame-type configuration", FETCH_CMD)
            validate_output(DATA_RES['SID_PORT_FRAME_TYPE'], f" == {frame_type}", f"Error: Acceptable frame on ingress port-{dutport}is not configured as {frame_typ}")
        else:
            VLAN_COMMON['port_frame_type']['SID_PORT_FRAME_TYPE'] = f"{frame_type}"
            put_exec(VLAN_COMMON['port_frame_type'],get_sid_value('SID_PORT_FRAME_TYPE'),IPATCH_CMD,f"\"{dutport}\"", f"Configuring port-type as {frame_type} on port-{dutport}")
            get_exec(get_sid_value('SID_PORT_FRAME_TYPE'),f"\"{dutport}\"",f"Verifying frame-type configuration", FETCH_CMD)
            validate_output(DATA_RES['SID_PORT_FRAME_TYPE'], f" == {frame_type}", f"Error: Acceptable frame on ingress port-{dutport}is not configured as {frame_typ}")
    
    
def config_ingrees_filter(filtr_typ, dutport, criteria="Creating_and_Verifying"):
    with allure.step(f"{criteria} filter-type as {filtr_typ} for port-{dutport}"):
        if filtr_typ == "enable":
            filtr_type = True
        else:
            filtr_type = False
        if criteria == "verify":
            get_exec(get_sid_value('SID_PORT_IN_FILTER'),f"\"{dutport}\"",f"Verifying ingress-filtering configuration", FETCH_CMD)
            validate_output(DATA_RES['SID_PORT_IN_FILTER'], f" == {filtr_type}", f"Error: Ingress-filtering on ingress port-{dutport} is not configured as {filtr_type}")
        else:
            VLAN_COMMON['ingress_filter']['SID_PORT_IN_FILTER'] = filtr_type
            put_exec(VLAN_COMMON['ingress_filter'],get_sid_value('SID_PORT_IN_FILTER'),IPATCH_CMD,f"\"{dutport}\"", f"Configuring port-type as {filtr_type} on port-{dutport}")
            get_exec(get_sid_value('SID_PORT_IN_FILTER'),f"\"{dutport}\"",f"Verifying ingress-filtering configuration", FETCH_CMD)
            validate_output(DATA_RES['SID_PORT_IN_FILTER'], f" == {filtr_type}", f"Error: Ingress-filtering on ingress port-{dutport} is not configured as {filtr_type}")
    
def config_pvid(pvid, dutport):
    with allure.step(f"Creating and verifying PVID-{pvid} on port-{dutport}"):
        VLAN_COMMON['pvid_config']['SID_PORT_PVID'] = pvid
        put_exec(VLAN_COMMON['pvid_config'],get_sid_value('SID_PORT_PVID'),IPATCH_CMD,f"\"{dutport}\"", f"Configuring pvid as {pvid} on port-{dutport}")
        get_exec(get_sid_value('SID_PORT_PVID'),f"\"{dutport}\"",f"Verifying PVID configuration", FETCH_CMD)
        validate_output(DATA_RES['SID_PORT_PVID'], f" == {pvid}", f"PVID-{pvid} on ingress port-{dutport} is not configured")
    
def config_vlan_transmitted(vid, dutport, transmit_typ = "tag"):
    with allure.step(f"Creating and verifying vlan-{vid} on egress port-{dutport} as {transmit_typ}"):
        if transmit_typ == "untag":
            value = "untagged" 
        elif transmit_typ == "tag":
            value = "tagged"
        KEY = IPTACH_BRIDGE_KEYS + ",0,"+f"\"{vid}\""+f",{dutport}"
        VLAN_COMMON['vlan_transmitted']['SID_BBC_FDB_VRE_PMAP_SVRE_VTX'] = f"{value}"
        put_exec(VLAN_COMMON['vlan_transmitted'],get_sid_value('SID_BBC_FDB_VRE_PMAP_SVRE_VTX'),IPATCH_CMD,f"{KEY}",f"configuring vlan transmitted as {transmit_typ} on {dutport}")
        get_exec(get_sid_value('SID_BBC_FDB_VRE_PMAP_SVRE_VTX'),f"{KEY}",f"Verifying vlan-transmitted configuration", FETCH_CMD)
        validate_output(DATA_RES['SID_BBC_FDB_VRE_PMAP_SVRE_VTX'], f" == {value}", f"Vlan transmitted is not configured as {transmit_typ} on port-{dutport}")
    
    
def port_associate_dissociate(vid, dutport, oper=""):
    with allure.step(f"{oper} port-{dutport} from vlan-{vid}"):
        if oper == "associate":
            KEY = IPTACH_BRIDGE_KEYS + ",0,"+f"\"{vid}\""+f",{dutport}" 
            VLAN_COMMON['port_associate']['SID_BBC_FDB_VRE_PMAP'][0]['SID_BBC_FDB_VRE_PMAP_PREF'] = dutport
            put_exec(VLAN_COMMON['port_associate'],get_sid_value('SID_BBC_FDB_VRE_PMAP'),IPATCH_CMD,f"{KEY}",f"VLAN-{vid} creation")
            get_exec(get_sid_value('SID_BBC_FDB_VRE_PMAP_PREF'),f"{KEY}",f"Verifying {dutport} is assosiated to Vlan-{vid}", FETCH_CMD)
            validate_output(DATA_RES['SID_BBC_FDB_VRE_PMAP_PREF'], f" == {dutport}", f" Dutport-{dutport} is not assosiate from VLAN-{vid}")
        elif oper == "dissociate":
            IPATCH_KEY = BRIDGE_KEYS + ",i:0,"+f"s:{vid}"+f",i:{dutport}"
            FETCH_KEY = IPTACH_BRIDGE_KEYS + ",0,"+f"\"{vid}\""+f",{dutport}"
    
            VLAN_COMMON['port_associate']['SID_BBC_FDB_VRE_PMAP'][0]['SID_BBC_FDB_VRE_PMAP_PREF'] = dutport
    
            put_exec(VLAN_COMMON['port_associate'],get_sid_value('SID_BBC_FDB_VRE_PMAP'),DEL_CMD,f"{IPATCH_KEY}",f"Dissociate port-{dutport} from Vlan-{vid}")
            get_exec(get_sid_value('SID_BBC_FDB_VRE_PMAP_PREF'),f"{FETCH_KEY}",f"Verifying {dutport} is assosiated to Vlan-{vid}", FETCH_CMD)
            validate_output(DATA_RES['RESPONSE_CODE'], f" == RESPONSE-CODE: class 4 detail 4 Client Error Not Found", f"Dutport-{dutport} is not dissosiate from VLAN-{vid}")
    
    
def vfy_vlan_capt_pkt(capture_pkts, inner_vid="", inner_tag="", outer_vid="", outer_tag=""):
    with allure.step(f"Verifying vlan packet capture"):
        if inner_vid == "":
            if validate_output(capture_pkts[1][24:28].lower(), f" == 88B5", "Error: Traffic received is not untag"):
                validate_output(capture_pkts[1][29:32].lower(), f" == 000", f"Error:vlan is not mapped correctly")
        elif outer_tag == "":
            int_inner_vid = int(inner_vid)
            inner_vid_hex = hex(int_inner_vid)[2:]
            if len(inner_vid_hex) != 3:
                inner_vid_hex = inner_vid_hex.zfill(3)
            if validate_output(capture_pkts[1][24:28].lower(), f" == {inner_tag}", "Error: Tag is not correct"):
                validate_output(capture_pkts[1][29:32].lower(), f" == {inner_vid_hex}", f"Error:vlan-{inner_vid} is not mapped correctly")
        else:
            int_inner_vid = int(inner_vid)
            int_outer_vid = int(outer_vid)
            inner_vid_hex = hex(int_inner_vid)[2:]
            outer_vid_hex = hex(int_outer_vid)[2:]
            if len(inner_vid_hex) != 3:
                inner_vid_hex = inner_vid_hex.zfill(3)
            if len(outer_vid_hex) != 3:
                outer_vid_hex = outer_vid_hex.zfill(3)
            if validate_output(capture_pkts[1][24:28].lower(), f" == {outer_tag}", "Error: Outer-Tag is not correct"):
                if validate_output(capture_pkts[1][29:32].lower(), f" == {outer_vid_hex}", "Error: Outer-Vid is not mapped correctly"):
                    if validate_output(capture_pkts[1][32:36].lower(), f" == {inner_tag}", "Error: Inner-Tag is not correct"):
                        validate_output(capture_pkts[1][37:40].lower(), f" == {inner_vid_hex}", "Error: Inner-Vid is not mapped correctly")


def vfy_port_counters(ing_port, eg_port, burst_nub="10", counter_type="transmit"):
    with allure.step(f"Verifying port-counters on ingress-port-{ing_port} and egress-port-{eg_port} for {counter_type} counter"):
        get_exec(get_sid_value('SID_INTF_STATI'),f"\"{ing_port}\"", f"Verify counters on ingress port-{ing_port}", FETCH_CMD)
        counter=DATA_RES['SID_INTF_STATI']['SID_INTF_RX_UC']
        if burst_nub == "continuous":
            burst_nub = counter
        if validate_output(DATA_RES['SID_INTF_STATI']['SID_INTF_RX_UC'], f" == {burst_nub}", f"Error: No. of unicast pkts received on ingress port is not equal to {burst_nub}"):

            get_exec(get_sid_value('SID_INTF_STATI'),f"\"{eg_port}\"", f"Verify counters on egress port-{eg_port}", FETCH_CMD)
            if counter_type == "transmit":
                validate_output(DATA_RES['SID_INTF_STATI']['SID_INTF_TX_UC'], f" == {burst_nub}", f"Error: No. of unicast pkts received on egress port is not equal to {burst_nub}")
            elif counter_type == "filter":
                validate_output(DATA_RES['SID_INTF_STATI']['SID_INTF_TX_UC'], f" == 0", f"Error: No. of unicast pkts received on egress port is not equal to 0")
                get_exec(get_sid_value('SID_INTF_RX_FILTERED'),f"\"{ing_port}\"", f"Verify filter counters on egress port-{eg_port}", FETCH_CMD)
                validate_output(DATA_RES['SID_INTF_RX_FILTERED'], f" == {burst_nub}", f"Error: No. of filtered pkts received on ingress port is not equal to {burst_nub}")
            elif counter_type == "not_received":
                validate_output(DATA_RES['SID_INTF_STATI']['SID_INTF_TX_UC'], f" == 0", f"Error: No. of unicast pkts received on egress port is not equal to 0")

def enable_disable_port(dutport, oper="disable"):
    with allure.step(f"{oper} port-{dutport}"):
        if oper == "enable":
            value = True
        else:
            value = False
        PORT_COMMON['port_link_up']['SID_INTF_ENABLED'] = value
        put_exec(PORT_COMMON['port_link_up'],get_sid_value('SID_INTF_ENABLED'),IPATCH_CMD,f"\"{dutport}\"",f"{oper} port-{dutport}")
        get_exec(get_sid_value('SID_INTF_ENABLED'),f"\"{dutport}\"", f"Verify port-{dutport} is {oper}", FETCH_CMD)
        validate_output(DATA_RES['SID_INTF_ENABLED'], f" == {value}", f"Error: Port-{dutport} is not {oper}")



def clear_port_counter(dutports):
    with allure.step(f"Clearing counters for {dutports}"):
        for i in dutports:
            put_exec(PORT_COMMON['clear_statistics'],get_sid_value('SID_INTF_CLEAR'),POST_CMD,f"--key s:{i}",f"Clearing Statistics on {i}")

def del_fdb_table_entry():
    with allure.step(f"Deleting FDB table entry"):
        Keys = IPTACH_BRIDGE_KEYS + ",0,"+"1,"+"A6-D3-73-EF-EA-1C"
        put_exec(MAC_COMMON['static_mac_creation'],get_sid_value('SID_BBC_FDB_FE'),DEL_CMD,Keys,"Clearing MAC address table")
        time.sleep(5) 
        get_exec(get_sid_value('SID_BBC_FDB_FE'),IPTACH_BRIDGE_KEYS,"Verify FDB table is empty", FETCH_CMD)
        validate_output(len(DATA_RES['SID_BBC_FDB_FE']),f" == 0", "Error: FDB table is not empty")

def vfy_fdb_entry(vid="", Smac="", Sport=""):
    with allure.step(f"Verifying FDB table for Vlan-{vid} smac-{Smac} on port-{Sport}"):
        KEY = IPTACH_BRIDGE_KEYS + ",0,"+f"\"{vid}\","+f"\"{Smac}\""
        get_exec(get_sid_value('SID_BBC_FDB_FE'),KEY,f"Verify MAC entry with {vid}",FETCH_CMD)
        if vid == "":
            get_exec(get_sid_value('SID_BBC_FDB_FE'),IPTACH_BRIDGE_KEYS,"Verify FDB table is empty", FETCH_CMD)
            validate_output(len(DATA_RES),f" == {5}", "Error: FDB table is not empty")
        else:
            print("fdb entry issssssssssss", vid, Smac, Sport)
            if validate_output(DATA_RES['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_ADDR'].find(f"{Smac}"),f" != {-1}", "Error: MAC entry is not present"):
                validate_output(DATA_RES['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_VIDS'],f" == {vid}", f"Error: MAC is not learnt on VLAN-{vid}")
                validate_output(DATA_RES['SID_BBC_FDB_FE']['SID_BBC_FDB_FE_PMAP'][0]['SID_BBC_FDB_FE_PMAP_PREF'],f" == {Sport}", f"Error: MAC is not learnt on {Sport}")

            
        
