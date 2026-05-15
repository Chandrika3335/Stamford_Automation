from start_end import *
from test_common_procs import *
from setup_validation import *
from lmstax_return_codes import *
from common.logger import get_logger

tree = ET.parse(sids_path)
root = tree.getroot()

PUT_CMD = "put"
DEL_CMD = "del"
POST_CMD = "post"
GET_CMD  = "get"
BRIDGE_KEYS = "--key s:b0,s:c0"
IPTACH_BRIDGE_KEYS = "\"b0\",\"c0\""
FETCH_CMD = "fetch"
IPATCH_CMD = "ipatch"

#msg = get_logger()

def get_sid_value(SID_NAME):
    ''' This function is to get SID value using SID name'''
    for inp in root.findall("./obj/[@full_name=\'%s\']"%SID_NAME):
        DATA[SID_NAME] = {}
        DATA[SID_NAME]['SID'] = inp.attrib['sid']
        return DATA[SID_NAME]['SID']

def get_sid_type(SID_NAME):
    ''' This function is to get SID type - list, container, leaf'''
    for inp in root.findall("./obj/[@full_name=\'%s\']"%SID_NAME):
        DATA[SID_NAME] = {}
        DATA[SID_NAME]['type'] = inp.attrib['keyword']
        return DATA[SID_NAME]['type']

def get_sid_name(SID):
    ''' This function is to get SID name using SID value'''
    for inp in root.findall("./obj/[@sid=\'%s\']"%SID):
        DATA[SID] = {}
        DATA[SID]['SID_NAME'] = inp.attrib['full_name']
        return DATA[SID]['SID_NAME']

def get_sid_last_name(SID):
    ''' This function is to get SID last name using SID value'''
    for inp in root.findall("./obj/[@sid=\'%s\']"%SID):
        DATA[SID] = {}
        loc_short_path = inp.attrib['short_path'].split("/")[-1]
        adoc_short_path = inp.attrib['adoc_path'].split("/")[-1]
        if ":" in adoc_short_path:
            first_val = adoc_short_path.split(":")[0]
            if first_val == "dot1as-ptp":
                DATA[SID]['SID_LAST_NAME'] = "ieee802-dot1as-ptp:"+inp.attrib['short_path'].split("/")[-1]
            elif first_val == "velocitysp-ptp":
                DATA[SID]['SID_LAST_NAME'] = "mchp-velocitysp-ptp:"+inp.attrib['short_path'].split("/")[-1]
            else:
                DATA[SID]['SID_LAST_NAME'] = inp.attrib['short_path'].split("/")[-1]
        else:
            DATA[SID]['SID_LAST_NAME'] = inp.attrib['short_path'].split("/")[-1]
        return DATA[SID]['SID_LAST_NAME']

def get_sid_full_path(SID):
    ''' This function is to get SID full path using SID value'''
    for inp in root.findall("./obj/[@sid=\'%s\']"%SID):
        DATA[SID] = {}
        DATA[SID]['SID_SHORT_PATH'] = inp.attrib['short_path']
        return DATA[SID]['SID_SHORT_PATH']

def get_sid_name_with_full_path(SID):
    ''' This function is to get SID name using SID value'''
    for inp in root.findall("./obj/[@short_path=\'%s\']"%SID):
        DATA[SID] = {}
        DATA[SID]['SID_NAME'] = inp.attrib['full_name']
        return DATA[SID]['SID_NAME']

def get_cmft_cli_url_path(SID_NAME,inp_keys="",oper=""):
    ''' This function is to get cmft url path
    This is exmple only - NOT TESTED'''
    for inp in root.findall("./obj/[@full_name=\'%s\']"%SID_NAME):
        DATA[SID_NAME] = {}
        DATA[SID_NAME]['SID'] = inp.attrib['sid']
        local_adoc_path = inp.attrib['adoc_path']
        actual_adoc_path = ""
        internal_adoc_path = "/"
        for val in local_adoc_path.split("/"):
            internal_adoc_path = internal_adoc_path.rstrip("/")+"/"+val
            if ":" in val:
                for local_inp in root.findall("./obj/[@adoc_path=\'%s\']"%internal_adoc_path):
                    ##local fix - need to change
                    if "sched-bridge" in val:
                        actual_adoc_path = actual_adoc_path+"ieee802-dot1q-sched-bridge:"+local_inp.attrib['full_path'].split("/")[-1]+"/"
                    else:
                        actual_adoc_path = actual_adoc_path+local_inp.attrib['full_path'].split("/")[-1]+"/"
            else:
                actual_adoc_path = actual_adoc_path+val+"/"
        actual_adoc_path = actual_adoc_path.rstrip("/")
        actual_adoc_path = str(actual_adoc_path).replace("[","(")
        actual_adoc_path = str(actual_adoc_path).replace("]",")")
        #below lines may not needed
        if oper == DEL_CMD:
            last_string = ""
            if re.search("\((.*)\)",actual_adoc_path.split("/")[-1]):
                for val in re.search("\((.*)\)",actual_adoc_path.split("/")[-1]).groups()[0].split(" "):
                    last_string+="("+val+")"
                actual_adoc_path = actual_adoc_path.replace(actual_adoc_path.split("/")[-1],re.sub("\(.*\)",last_string,actual_adoc_path.split("/")[-1]))
        else:
            actual_adoc_path = actual_adoc_path.replace(actual_adoc_path.split("/")[-1],re.sub("\(.*\)","",actual_adoc_path.split("/")[-1]))
        temp_local_adoc_path = actual_adoc_path.split("/")
        i = 0
        out_val = ""
        for val in temp_local_adoc_path:
            if re.search("\((\S+\s\S+)\)",val):
                for in_val in re.search("\((\S+\s\S+)\)",val).groups()[0].split(" "):
                    out_val+="("+in_val+")"
                temp_local_adoc_path[i] = val.split("(")[0]+out_val
            i+=1
        actual_adoc_path = "/".join(temp_local_adoc_path)
        ###################
        if inp_keys != "":
            inp_keys = re.sub("--key|s:|i:| ","",inp_keys)
            i = 1
            for val in inp_keys.split(","):
                if test_exec_method == "ctcli":
                    actual_adoc_path = re.sub(r'^((.*?(name|vids|port-ref|database-id|pcp|index|traffic-class|ip|instance-index|ltc-index|flow-meter-instance-id|stream-gate-instance-id|stream-filter-instance-id|destination-prefix).*?){%r})'%i, r'\1=\'%s\''%val, actual_adoc_path)
                else:
                    actual_adoc_path = re.sub(r'^((.*?(name|vids|port-ref|database-id|pcp|index|traffic-class|ip|instance-index|ltc-index|flow-meter-instance-id|stream-gate-instance-id|stream-filter-instance-id|destination-prefix).*?){%r})'%i, r'\1=%s'%val, actual_adoc_path)
                i = i+1
        actual_adoc_path = str(actual_adoc_path).replace("(","[")
        actual_adoc_path = str(actual_adoc_path).replace(")","]")
        DATA[SID_NAME]['cmft_adoc_path'] = actual_adoc_path
        if test_exec_method == "ctcli":
            cfmt_get_cli_cmd = f"cd {ctcli_path};{ctcli_path}/mvdct d mup1+tcp://{current_dut_address} get {DATA[SID_NAME]['cmft_adoc_path']}"
        else:
            cfmt_get_cli_cmd = f"cd {mup1ct_path};dr 'echo -e \"---\n- {DATA[SID_NAME]['cmft_adoc_path']}\" | {mup1ct_path}/mup1cc -d termhub://{current_dut_address} -m fetch -w'"
        return DATA[SID_NAME]['cmft_adoc_path']

def put_cmft_cli_url_path(inp_cmd,inp_keys=""):
    ''' This is to create cmft_cli put operation'''
    ''' NOT TESTED'''
    if not re.search(".*echo \"(.*)\" |",inp_cmd):
        return
    inp_cmd_local = re.match(".*echo \"(.*)\" |",inp_cmd)
    a = inp_cmd_local.groups(0)[0]
    temp = {}
    temp_dict = {}
    temp_list = []
    #a=a.replace("\"","")
    a=a.replace("\\","")
    a = a.replace("true","True")
    a = a.replace("false","False")
    a= eval(a)
    DATA_RES = {}
    DATA_RES.clear()
    for keys in a.keys():
       cli_url_path = get_cmft_cli_url_path(get_sid_name(keys))
       cli_url_path = str(cli_url_path).replace("[","(")
       cli_url_path = str(cli_url_path).replace("]",")")
       cli_url_path = cli_url_path.rstrip("/")
       ###
       #below lines may not needed
       #last_string = ""
       #for val in re.search("\((.*)\)",cli_url_path.split("/")[-1]).groups()[0].split(" "):
       #    last_string+="("+val+")"
       #cli_url_path = cli_url_path.replace(cli_url_path.split("/")[-1],re.sub("\(.*\)",last_string,cli_url_path.split("/")[-1]))
       cli_url_path = cli_url_path.replace(cli_url_path.split("/")[-1],re.sub("\(.*\)","",cli_url_path.split("/")[-1]))
       ####
       if inp_keys != "":
           inp_keys = re.sub("--key|s:|i:| ","",inp_keys)
           i = 1
           for val in inp_keys.split(","):
               if test_exec_method == "ctcli":
                   cli_url_path = re.sub(r'^((.*?(name|database-id|vids|pcp|index|traffic-class|ip|instance-index|ltc-index|flow-meter-instance-id|stream-gate-instance-id|stream-filter-instance-id|destination-prefix).*?){%r})'%i, r'\1=\'%s\''%val, cli_url_path)
               else:
                   cli_url_path = re.sub(r'^((.*?(name|database-id|vids|pcp|index|traffic-class|ip|instance-index|ltc-index|flow-meter-instance-id|stream-gate-instance-id|stream-filter-instance-id|destination-prefix).*?){%r})'%i, r'\1=%s'%val, cli_url_path)
               i = i+1
    for val in a:
        if type(a[val]) == dict:
           DATA_RES[get_sid_name(val)] =  call_sid_get_dict_cfmt_cli(a[val],temp,val).copy()
        elif type(a[val]) == list:
            for val1 in a[val]:
                if type(val1) == dict:
                    temp_list.append(call_sid_get_dict_cfmt_cli(val1,temp,val).copy())
                elif type(val1) == list:
                    for val2 in a[val][val1]:
                        if type(val1) == dict:
                            temp_list.append(call_sid_get_dict_cfmt_cli(val2,temp,val1).copy())
                else:
                    temp_dict[get_sid_last_name(val+val1)] = a[val][val1]
            if temp_dict != {}:
                DATA_RES[get_sid_last_name(val)] = temp_dict
            if temp_list != []:
                DATA_RES[get_sid_last_name(val)] = temp_list
        else:
            DATA_RES[get_sid_last_name(val)] =  a[val]
    cli_url_path = str(cli_url_path).replace("(","[")
    cli_url_path = str(cli_url_path).replace(")","]")
    if test_exec_method == "ctcli":
        cli_url_path = str(cli_url_path).replace("True","true")
        cli_url_path = str(cli_url_path).replace("False","false")
    for keys in DATA_RES.keys():
        local_val = str(DATA_RES[keys]).replace("'","\\\"")
        if test_exec_method == "ctcli":
            local_val = str(local_val).replace("True","true")
            local_val = str(local_val).replace("False","false")
        if test_exec_method == "ctcli":
            cfmt_put_cli_cmd = f"cd {ctcli_path};{ctcli_path}/mvdct d mup1+tcp://{current_dut_address} set {cli_url_path} \"{local_val}\""
        else:
            cfmt_put_cli_cmd = f"cd {mup1ct_path};dr 'echo \"- {cli_url_path}\": \"{local_val}\"| {mup1ct_path}/mup1cc -d termhub://{current_dut_address} -m ipatch'"
        return cfmt_put_cli_cmd 

def call_sid_get_dict_cfmt_cli(value,cmd,prev_sid):
    '''This function for put command from cmft cli
     NOT TESTED
     '''
    for keys in value.keys():
        if get_sid_name(prev_sid) == None:
            continue
        if get_sid_name(prev_sid+keys) == get_sid_name(prev_sid):
            call_sid_get_dict_cfmt_cli(value[keys],cmd,prev_sid)
        elif type(value[keys]) == str or type(value[keys]) == int or type(value[keys]) == bool:
            cmd[get_sid_last_name(prev_sid+keys)] = value[keys]
        elif type(value[keys]) == list:
            temp_list = []
            for val in value[keys]:
                if type(val) == dict:
                    cmd[get_sid_last_name(keys+prev_sid)] = {}
                    abcd = call_sid_get_dict_cfmt_cli(val,cmd[get_sid_last_name(keys+prev_sid)],prev_sid+keys)
                    temp_list.append(abcd)
                elif type(val) == list:
                    cmd[get_sid_last_name(keys+prev_sid)] = []
                else:
                    cmd[get_sid_last_name(keys+prev_sid)] = val
            cmd[get_sid_last_name(keys+prev_sid)] = temp_list
        elif type(value[keys]) == dict:
            cmd[get_sid_last_name(keys+prev_sid)] = {}
            call_sid_get_dict_cfmt_cli(value[keys],cmd[get_sid_last_name(keys+prev_sid)],prev_sid+keys)
    return cmd

def call_sid_get_dict(value,cmd,prev_sid):
    '''This function convert the get output to 
       user readable SID format
     '''
    for keys in value.keys():
        if get_sid_name(prev_sid) == None:
            continue
        if get_sid_name(prev_sid+keys) == get_sid_name(prev_sid):
            call_sid_get_dict(value[keys],cmd,prev_sid)
        elif type(value[keys]) == str or type(value[keys]) == int or type(value[keys]) == bool:
            cmd[get_sid_name(prev_sid+keys)] = value[keys]
        elif type(value[keys]) == list:
            temp_list = []
            for val in value[keys]:
                if type(val) == dict:
                    cmd[get_sid_name(keys+prev_sid)] = {}
                    abcd = call_sid_get_dict(val,cmd[get_sid_name(keys+prev_sid)],prev_sid+keys)
                    temp_list.append(abcd)
                elif type(val) == list:
                    cmd[get_sid_name(keys+prev_sid)] = []
                else:
                    cmd[get_sid_name(keys+prev_sid)] = val
            cmd[get_sid_name(keys+prev_sid)] = temp_list
        elif type(value[keys]) == dict:
            cmd[get_sid_name(keys+prev_sid)] = {}
            call_sid_get_dict(value[keys],cmd[get_sid_name(keys+prev_sid)],prev_sid+keys)
    return cmd

def call_sid_get_dict_cmft(value,cmd,prev_sid):
    '''This function convert the get output to
       user readable SID format
    '''
    for keys in value.keys():
        if keys == "static-vlan-registration-entries":
            local_keys = "map-type/"+keys+"/"
        else:
            local_keys = ""
        if get_sid_name_with_full_path(prev_sid) == None:
            continue
        if get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys) == get_sid_name_with_full_path(prev_sid.rstrip("/")):
            call_sid_get_dict_cmft(value[keys],cmd,prev_sid)
        elif type(value[keys]) == str or type(value[keys]) == int or type(value[keys]) == bool:
            cmd[get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys)] = value[keys]
        elif type(value[keys]) == list:
            temp_list = []
            for val in value[keys]:
                if type(val) == dict:
                    cmd[get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys)] = {}
                    abcd = call_sid_get_dict_cmft(val,cmd[get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys)],prev_sid+"/"+local_keys+keys)
                    temp_list.append(abcd)
                elif type(val) == list:
                    cmd[get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys)] = []
                else:
                    cmd[get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys)] = val
            cmd[get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys)] = temp_list
        elif type(value[keys]) == dict:
            cmd[get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys)] = {}
            call_sid_get_dict_cmft(value[keys],cmd[get_sid_name_with_full_path(prev_sid+"/"+local_keys+keys)],prev_sid+"/"+local_keys+keys)
    return cmd


def call_sid_put_dict(value,cmd,prev_sid):
    '''This function make the put/post command from user inputs
     '''
    for keys in value.keys():
        #prev_sid = int(get_sid_value(keys))
        if get_sid_type(keys) == str or  get_sid_type(keys) == int or get_sid_type(keys) == bool or get_sid_type(keys) == "leaf":
            cmd[int(get_sid_value(keys))-prev_sid] = value[keys]
        elif get_sid_type(keys) == "list":
            if not int(get_sid_value(keys))-prev_sid in cmd:
                cmd[int(get_sid_value(keys))-prev_sid] = []
            list_int_temp = int(get_sid_value(keys))-prev_sid
            prev_sid = int(get_sid_value(keys))
            leaf = {}
            leaf1 = {}
            leaf2 = {}
            leaf0 = []
            leaf00 = {}
            leaf00[list_int_temp] = {}
            for val in value[keys]:
                if type(val) == dict:
                     leaf0.append(call_sid_put_dict(val, {},int(prev_sid)))
                elif get_sid_type(val) == "container":
                    if not int(get_sid_value(val))-prev_sid in cmd:
                        leaf[int(get_sid_value(val))-prev_sid] = {}
                    container_int_temp = int(get_sid_value(val))-prev_sid
                    leaf[container_int_temp] = call_sid_put_dict(value[keys][val], {},int(get_sid_value(val)))
                elif get_sid_type(val) == "list":
                    int_list_temp = int(get_sid_value(val))-prev_sid
                    prev_sid = int(get_sid_value(val))
                    if not int_list_temp in leaf1:
                        leaf1[int_list_temp] = []
                    for val1 in value[keys][val]:
                        leaf3 = {}
                        if type(val1) == dict:
                            leaf2 = call_sid_put_dict(val1, {}, prev_sid)
                        else:
                            leaf3[int(get_sid_value(val1))-prev_sid] = value[keys][val][val1]
                        if leaf2 != {}:
                            leaf1[int_list_temp].append(leaf2)
                        if leaf3 != {}:
                            leaf1[int_list_temp].append(leaf3)
                else:
                    leaf[int(get_sid_value(val))-prev_sid] = value[keys][val]
            leaf.update(leaf1)
            if len(leaf0) > 0:
                for x in leaf0:
                    cmd[list_int_temp].append(x)
            else:
                cmd[list_int_temp].append(leaf)
        elif get_sid_type(keys) == "container":
            if not int(get_sid_value(keys))-prev_sid in cmd:
                cmd[int(get_sid_value(keys))-prev_sid] = {}
            container_int_temp = int(get_sid_value(keys))-prev_sid
            prev_sid = int(get_sid_value(keys))
            cmd[container_int_temp] = call_sid_put_dict(value[keys],cmd[container_int_temp], int(get_sid_value(keys)))

    return cmd

def get_exec(sid,keys="",allure_step="",oper = "get",config_type="non_default"):
    DATA_RES.clear()
    msg = get_logger()
    if allure_step == "":
        allure_step = "Get operation ouput"
    if test_exec_method in ["ctcli","mup1cc"]:
        get_cfmt_cmd = get_cmft_cli_url_path(get_sid_name(sid),keys)
        if test_exec_method == "ctcli":
            cmd = f"cd {ctcli_path};{ctcli_path}/mvdct d mup1+tcp://{current_dut_address} get {get_cfmt_cmd}"
            msg.info(cmd)
            res1  = subprocess.getoutput(f"cd {mup1ct_path};{cmd}")
            msg.info(res1)
            res1 = res1.replace("ieee802-dot1q-sched-bridge:","")
            res2 = yaml.safe_load(res1)
        else:
            cmd = f"cd {mup1ct_path};dr 'echo -e \"---\n- {get_cfmt_cmd}\" | {mup1ct_path}/mup1cc -d termhub://{current_dut_address} -m fetch -w'"
            msg.info(cmd)
            res1  = subprocess.getoutput(f"cd {mup1ct_path};{cmd}")
            msg.info(res1)
            res1 = res1.replace("ieee802-dot1q-sched-bridge:","")
            res2 = yaml.safe_load(res1)
            a = res2[0]
            a1 = a
            temp = {}
            temp_dict = {}
            temp_list = []
            val_short_path = get_sid_full_path(sid) 
            for val in a:
                if type(a[val]) == dict and len(a[val]) != 0:
                    DATA_RES[get_sid_name(sid)] =  call_sid_get_dict_cmft(a[val],temp,val_short_path).copy()
                elif type(a[val]) == list and len(a[val]) != 0:
                    for val1 in a[val]:
                        if type(val1) == dict:
                            temp_list.append(call_sid_get_dict_cmft(val1,temp,val_short_path).copy())
                        elif type(val1) == list:
                            for val2 in a[val][val1]:
                                if type(val1) == dict:
                                    temp_list.append(call_sid_get_dict_cmft(val2,temp,val_short_path+"/"+val1).copy())
                        else:
                            temp_dict[get_sid_name_with_full_path(val_short_path+"/"+val1)] = a[val][val1]
                    if temp_dict != {}:
                        DATA_RES[get_sid_name_with_full_path(val_short_path)] = temp_dict
                    if temp_list != []:
                        DATA_RES[get_sid_name_with_full_path(val_short_path)] = temp_list
                else:
                    DATA_RES[get_sid_name_with_full_path(val_short_path)] =  a[val]
    elif test_exec_method not in ["ctcli","mup1cc"] and config_type == "default":
        if oper == FETCH_CMD:
            if keys == "":
                cmd = f"cd {mup1ct_path}; dr \'echo [{sid}] | diag2cbor.rb | {mup1ct_path}/mup1ct cc fetch -d termhub://{current_dut_address} --content-type 141 --accept 142 --flag d=a | cbor-diag\'"
            else:
                keys = str(keys).replace("\"","\\\"")
                cmd = f"cd {mup1ct_path}; dr \'echo [{sid}, {keys}] | diag2cbor.rb | {mup1ct_path}/mup1ct cc fetch -d termhub://{current_dut_address} --content-type 141 --accept 142 --flag d=a | cbor-diag\'"
        else:
            cmd = f"dr \'{mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} cc get --sid {sid} {keys} --flag d=a | cbor-diag\'"
    else:
        if oper == FETCH_CMD:
            if keys == "":
                cmd = f"cd {mup1ct_path}; dr \'echo [{sid}] | diag2cbor.rb | {mup1ct_path}/mup1ct cc fetch -d termhub://{current_dut_address} --content-type 141 --accept 142 | cbor-diag\'"
            else:
                keys = str(keys).replace("\"","\\\"")
                cmd = f"cd {mup1ct_path}; dr \'echo [{sid}, {keys}] | diag2cbor.rb | {mup1ct_path}/mup1ct cc fetch -d termhub://{current_dut_address} --content-type 141 --accept 142 | cbor-diag\'"
        else:
            cmd = f"dr \'{mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} cc get --sid {sid} {keys} | cbor-diag\'"
        
        msg.info(cmd)
        res1  = subprocess.getoutput(f"cd {mup1ct_path};{cmd}")
        msg.info(res1)
        if re.search("RESPONSE-CODE: class (\\d+) detail (\\d+)\\s+(\\D+)",res1):
            tm = re.search("RESPONSE-CODE: class (\\d+) detail (\\d+)\\s+([a-zA-Z0-9\\s]+)\\n",res1)
            DATA_RES["RESPONSE_CODE"] = tm.group(0)
            DATA_RES["CLASS"] = tm.group(1)
            DATA_RES["CODE"] = tm.group(2)
            DATA_RES["NAME"] = tm.group(3)
            if int(DATA_RES["CLASS"]) != CLASS_CODES.SUCCESS_CODES.value:
                print("Test failed for the given command",cmd, res1)
                DATA_RES["result"] = "Fail"
                with allure.step(allure_step):
                    allure.attach(str(res1), name="GET command actual output")
                #pytest.fail(f"Get for {sid} failed", pytrace=True)
                return DATA_RES
        res2 = res1.replace("_\n","")
        res3 = res2.replace("_ ","")
        res4 = res3.split("Content\n")
        res5 = res4[1].replace("_.","")
        res6= re.sub("_\\d","",res5)
        res7 = res6.replace(" ","")
        res8 = res7.replace("\n","")
        res9 = res8.replace(",}","}")
        res10 = res9.replace(",]","]")
        res11 = res10.replace("h'","'")
        res11 = res11.replace("true","True")
        res11 = res11.replace("false","False")
        if  re.search(r"(\d+\(\[[0-9a-f-,]+\]\))",res11) != None:
            te = re.findall(r"(\d+\(\[[0-9a-f-,]+\]\))",res11)
            for val in te:
                res11 = res11.replace(val, f"\"{val}\"")
        #res12 = re.sub(r'([0-9]+):',r'"\1":',res11)
        res12 = eval(res11)
        a=res12
        temp = {}
        temp_dict = {}
        temp_list = []
        for val in a:
            if type(a[val]) == dict and len(a[val]) != 0:
                DATA_RES[get_sid_name(val)] =  call_sid_get_dict(a[val],temp,val).copy()
            elif type(a[val]) == list and len(a[val]) != 0:
                for val1 in a[val]:
                    if type(val1) == dict:
                        temp_list.append(call_sid_get_dict(val1,temp,val).copy())
                    elif type(val1) == list:
                        for val2 in a[val][val1]:
                            if type(val1) == dict:
                                temp_list.append(call_sid_get_dict(val2,temp,val1).copy())
                    else:
                        temp_dict[get_sid_name(val+val1)] = a[val][val1]
                if temp_dict != {}:
                    DATA_RES[get_sid_name(val)] = temp_dict
                if temp_list != []:
                    DATA_RES[get_sid_name(val)] = temp_list
            else:
                DATA_RES[get_sid_name(val)] =  a[val]
        msg.info(DATA_RES)
        with allure.step(allure_step):
            allure.attach(str(res11),name="GET command actual output")
            allure.attach(str(DATA_RES),name="GET output in SID Format")

def put_exec(inp,sid,oper="",keys="",allure_step="",put_user_check=0):
    DATA_RES.clear()
    msg = get_logger()
    if allure_step == "":
        allure_step = f"{oper}_operation on {sid}"
    if oper == "":
        oper = PUT_CMD
    if inp == "startup-config" and oper == DEL_CMD:
        delete_startup_cmd = f"cd {mup1ct_path};dr \'{mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address}  coap del startup-config | cbor-diag --to diag\'"
        msg.info(delete_startup_cmd)
        cmd_op = subprocess.getoutput(delete_startup_cmd)
        msg.info(cmd_op)
        if allure_step == "":
              allure_step = "Deleting start-up config"
        with allure.step(allure_step):
            allure.attach(delete_startup_cmd,name = f"Command input")
            allure.attach(cmd_op,name = f"command output")
        return
    if int(sid) in [int(get_sid_value('SID_SYSTEM_RESTART')), int(get_sid_value('SID_INTF_CLEAR')),int(get_sid_value('SID_SYSTEM_SAVE_CONFIG'))]:
        ##Below lines need fix based on recent changes
        #put_command_actual = f"cd {mup1ct_path};dr \'{mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} cc post --sid {sid} {keys} \'"
        if int(sid) in [int(get_sid_value('SID_INTF_CLEAR'))]:
            put_command_actual = "cd "+mup1ct_path+";dr 'echo \"{_["+sid+",\\\""+keys.split(":")[1]+"\\\"]: null }\" | cbor-diag --to bytes | "+mup1ct_path+"/mup1ct -t cc post -d termhub://"+current_dut_address+" --content-type 142 --accept -142 | cbor-diag --to diag'"
        if int(sid) in [int(get_sid_value('SID_SYSTEM_RESTART')),int(get_sid_value('SID_SYSTEM_SAVE_CONFIG'))] :
            put_command_actual = "cd "+mup1ct_path+";dr 'echo \"{"+sid+": null }\" | cbor-diag --to bytes | "+mup1ct_path+"/mup1ct -t cc post -d termhub://"+current_dut_address+" --content-type 142 --accept -142 | cbor-diag --to diag'"
        restart_op = subprocess.getoutput(put_command_actual)
        msg.info(put_command_actual)
        msg.info(restart_op)
        if allure_step == "" and int(sid) == int(get_sid_value('SID_SYSTEM_RESTART')):
            allure_step = "Restarting Device"
        with allure.step(allure_step):
            allure.attach(put_command_actual,name = f"Command input")
            allure.attach(restart_op,name = f"command output")
        return
    call_command = call_sid_put_dict(inp,{},0)
    if re.search(r"(\d+\(h\'[0-9a-f]+\'\))",str(call_command))!= None:
        gps = re.search(r"(\"(\d+\(h\'[0-9a-f]+\'\))\")",str(call_command)).groups()
        call_command = str(call_command).replace(f"{gps[0]}",f"{gps[1]}")
        #gps = re.search(r"(\"(\d+\(h\'[0-9a-f]+\'\))\")",str(call_command)).groups()
        #call_command = str(call_command).replace(f"{gps[0]}",f"{gps[1]}")
        put_command = f"cd {mup1ct_path};dr \"echo \\\"{call_command}\\\" | cbor-diag --to bytes > val\""
    else:
        ###Below line needs some fix
        if oper == IPATCH_CMD:
            if test_exec_method not in ["ctcli","mup1cc"]:
                call_command = str(call_command).replace(f"{sid}:",f"[{sid}, {keys}]:")
            call_command = str(call_command).replace("\"","\\\"")
            call_command = str(call_command).replace("'","\\\"")
            put_command = f"cd {mup1ct_path};dr \'echo \"{call_command}\" | diag2cbor.rb > val\'"
        else:
            call_command = str(call_command).replace("'","\\\"")
            put_command = f"cd {mup1ct_path};dr \'echo \"{call_command}\" | cbor-diag --to bytes > val\'"
    put_command = put_command.replace("True","true")
    put_command = put_command.replace("False","false")
    #print("\033[92m The pre command is\n", put_command)
    if re.search(r"DutPorts_[0-9]+\[\d+\]",put_command)!= None:
        te = re.findall(r"DutPorts_[0-9]+\[\d+\]",put_command)
        for val in te:
            x = re.search("(DutPorts_[0-9]+)\\[(\\d+)\\]",val).groups()
            if oper == IPATCH_CMD:
                put_command = put_command.replace(f"\\\"{val}\\\"",str(val))
            put_command = put_command.replace(val,str(eval(x[0])[eval(x[1])]))
    if re.search(r"DutPorts_BB_[0-9]+\[\d+\]",put_command)!= None:
        te = re.findall(r"DutPorts_BB_[0-9]+\[\\d+\]",put_command)
        for val in te:
            x = re.search("(DutPorts_BB_[0-9]+)\\[(\\d+)\\]",val).groups()
            if oper == IPATCH_CMD:
                put_command = put_command.replace(f"\\\"{val}\\\"",str(val))
            put_command = put_command.replace(val,str(eval(x[0])[eval(x[1])]))
    if test_exec_method in ["ctcli","mup1cc"]:
        if oper == DEL_CMD:
            local_cmnd = get_cmft_cli_url_path(get_sid_name(sid),keys,DEL_CMD)
            if test_exec_method == "mup1cc":
                cmft_put_cmd_local = f"cd {mup1ct_path};dr 'echo  \"- {local_cmnd}\": null | {mup1ct_path}/mup1cc -d termhub://{current_dut_address} -m ipatch'"
            else:
                cmft_put_cmd_local = f"cd {ctcli_path};{ctcli_path}/mvdct d mup1+tcp://{current_dut_address} del {local_cmnd}"
        else:
            cmft_put_cmd_local = put_cmft_cli_url_path(put_command,keys)
        with allure.step(allure_step):
            msg.info(cmft_put_cmd_local)
            put_command = f"{cmft_put_cmd_local}"
            allure.attach(put_command,name=f"ipatch command")
            res1 = subprocess.getoutput(put_command)
            msg.info(res1)
            allure.attach(res1,name = f"ipatch command output")
    else:
        with allure.step(allure_step):
            allure.attach(put_command,name=f"{oper} pre-command")
            msg.info(put_command)
            res1 = subprocess.getoutput(put_command)
            msg.info(res1)
            if any([val in res1 for val in ["Error Bad Request","Client Error Not Found", "Failed all parsers"]]):
                print("\033[91m Test failed for the given command",put_command, res1)
                DATA_RES["result"] = "Fail"
                allure.attach(res1, name=f"{oper} pre-command output")
                pytest.fail(f"{oper} pre command for {sid} failed", pytrace=True)
                return DATA_RES
            if oper == DEL_CMD:
                #put_command_actual = f"cd {mup1ct_path};dr \'{mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} cc {oper} --sid {sid} {keys}\'"
                put_command_actual = f"cd {mup1ct_path};dr \'{mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} cc {oper} --sid {sid} {keys}\'"
            elif oper == IPATCH_CMD:
                put_command_actual = f"cd {mup1ct_path};dr \'cat val | {mup1ct_path}/mup1ct cc ipatch -d termhub://{current_dut_address} --content-type 142 --accept -1\'"
            else:
                put_command_actual = f"cd {mup1ct_path};dr \'cat val | {mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} cc {oper} --sid {sid} {keys}\'"
            #print("\033[95m \nThe put/post command is: \n",put_command_actual)
            msg.info(put_command_actual)
            res2 = subprocess.getoutput(put_command_actual)
            msg.info(res2)
            allure.attach(put_command_actual,name = f"{oper} command")
            allure.attach(res2,name = f"{oper} command output")
            if re.search("RESPONSE-CODE: class (\\d+) detail (\\d+)\\s+(\\D+)",res2):
                tm = re.search("RESPONSE-CODE: class (\\d+) detail (\\d+)\\s+([a-zA-Z0-9\\s]+)",res2)
                DATA_RES["RESPONSE_CODE"] = tm.group(0)
                DATA_RES["CLASS"] = tm.group(1)
                DATA_RES["CODE"] = tm.group(2)
                DATA_RES["NAME"] = tm.group(3)
                if int(DATA_RES["CLASS"]) != CLASS_CODES.SUCCESS_CODES.value:
                    allure.attach(res2,name = f"{oper} command output")
                    print("Test failed for the given command",put_command, res1)
                    DATA_RES["result"] = "Fail"
                    if put_user_check == 0:
                        pytest.fail(f"{oper} operation for {sid} failed", pytrace=True)
                    msg.error(DATA_RES)
                    return DATA_RES
        msg.info(DATA_RES)
    
def get_out_to_yaml_format_dummy_function(val_out):
    '''provide get_exec output as input to this function, example:
    get_out_to_yaml_format_dummy_function(get_exec(7109,"--key s:b0,s:c0"))
    '''
    file = open(os.getcwd()+"/../temp.yaml",'w')
    yaml.Dumper.ignore_aliases = lambda *args : True
    yaml.dump(val_out, file,  default_flow_style=False,sort_keys=False)
    file.close()

def tcl(command):
    command_line = shlex.split(command)
    output = subprocess.check_output(command_line)
    return output

def setup():
    for dut_id in range(1,int(Num_Duts)+1):
        ping_out = ping_check(dut_id)
        if ping_out == "FAIL":
            pytest.exit(f"Device {dut_id} is not rachable")
        else:
            with allure.step("Checking Ping"):
                allure.attach(ping_out, name = f"Version Info")
        put_exec("startup-config","",DEL_CMD,"",f"Deleting Start-up Config")
        put_exec(DATA['testcases']['common'],get_sid_value('SID_SYSTEM_RESTART'))
        time.sleep(5)

def validate_output(actual,expected,comment=""):
    if "==" in expected:
        value = expected.split("==")[1].strip()
    elif "!=" in expected:
        value = expected.split("!=")[1].strip()
    match = re.search(r"(!=|==)", expected)
    if match:
        matched = match.group(1)
#    expression = expected.strip(", ==")
    value =  f"{value!r}"
    actual = f"{str(actual).strip()!r}"
    with allure.step("verification Status:{}"):
        if (matched == "=="):
            if (actual.lower() != value.lower()):
                allure.attach(value, "Result.log", allure.attachment_type.TEXT)
                pytest.fail(comment, pytrace=True)
            else:    
                return True
        elif (matched == "!="):
            if (actual.lower() != value.lower()):
                return True
            else:
                allure.attach(value, "Result.log", allure.attachment_type.TEXT)
                pytest.fail(comment, pytrace=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-ip", "--dut_ip", help="Dut IP")
    parser.add_argument("-operation", "--operation", help="put/post/del/get")
    parser.add_argument("-command", "--command", help="command for put/post/del operation")
    parser.add_argument("-sid", "--sid_value", help="SID value to get")
    parser.add_argument("-keys", "--key_inputs", help="Key values")
    args = parser.parse_args()
    global current_dut_address
    if args.dut_ip:
        current_dut_address = args.dut_ip
    else:
        print("please provide dut ip and re-execute the test")
        sys.exit(127)
    if args.operation:
        operation = args.operation
    else:
        print("please provide operation: put/get/post/del")
        sys.exit(127)

    if args.sid_value:
        sid = args.sid_value
    else:
        print("please sid value to get and re-execute the test")
        sys.exit(127)

    if args.key_inputs:
        keys  = args.key_inputs
    else:
        keys = ""
    if operation.lower() in ["put","post","del"]:
        if args.command:
            command = args.command
            a= eval(command)
            temp = {}
            temp_dict = {}
            temp_list = []
            DATA_RES = {}
            for val in a:
                if type(a[val]) == dict:
                    DATA_RES[get_sid_name(val)] =  call_sid_get_dict(a[val],temp,val).copy()
                elif type(a[val]) == list:
                    for val1 in a[val]:
                        if type(val1) == dict:
                            temp_list.append(call_sid_get_dict(val1,temp,val).copy())
                        elif type(val1) == list:
                            for val2 in a[val][val1]:
                                if type(val1) == dict:
                                    temp_list.append(call_sid_get_dict(val2,temp,val1).copy())
                        else:
                            temp_dict[get_sid_name(val+val1)] = a[val][val1]
                    if temp_dict != {}:
                        DATA_RES[get_sid_name(val)] = temp_dict
                    if temp_list != []:
                        DATA_RES[get_sid_name(val)] = temp_list
                else:
                    DATA_RES[get_sid_name(val)] =  a[val]
            print(DATA_RES)
            put_exec(DATA_RES,sid,operation,keys)
        else:
            print(f"please provide command for {operation} the test")
            sys.exit(127)
    else:
        get_exec(sid,keys)

if __name__ == "__main__" :
    main()
