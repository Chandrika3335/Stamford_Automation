import os
import sys
import yaml

###Defaults####
fgtype = None
stcipaddress = None
StcPorts = {}
Num_Duts = 1
port_min = 1
port_max = 8
StcPorts = port_max-port_min
DutPorts = port_max-port_min
net_port = None
netport_dut = None
pc_port = 22 #SSH to termhub PC
pcip = None
pc_ip = None
pc_uname = "sw_automation"
pc_pwd = "Microchip@123"
bb_ports = None
answer = "y"
dut_no = 0
fgen = None
DUTports = 0
tc_exec_timeout = "30"
testcenter = 0
project_name = "lmstax"
sw_path = None
ct_cli_path = None
sids_path = None
mup1ct_path = None
lmstax_sw_path = None
test_exec_method = None
pf_name = None
exb_design_name = None

#################

def display_msg(saved):
    global msg
    if saved == "":
        msg = 'None'
    else:
        msg = saved

def get_range(range1):
    num_list = []
    if "[" in range1: #type(eval(range1)) == list:
        range1 = ' '.join(str(temp) for temp in eval(range1))
    if type(range1) == list:
        range1 = ' '.join(str(temp) for temp in range1)
    for element in range1.split(","):
        for space_element in element.split(" "):
            if space_element != ""  and space_element != " ":
                num_range = space_element.split("-")
                from_num = num_range[0]
                to_num = num_range[-1]
                if from_num > to_num:
                    tmp_num = from_num
                    from_num = to_num
                    to_num = tmp_num
                for num in range(int(from_num),int(to_num)+1):
                    num_list.append(num)
    return num_list

if os.path.isfile(os.getcwd()+"/../hw_cfg.yaml"):
    answer = input("hw_cfg.yaml file exists, want to overwrite (y/n)?")
    if answer not in ["y","yes","Y"]: 
        sys.exit("No Change")
    else:
        print("********Hardware configuration file will now be created*****")
    if os.path.isfile(os.getcwd()+"/../hw_cfg.yaml"):
        with open(os.getcwd()+"/../hw_cfg.yaml") as file:
            old_inputs = yaml.load(file, Loader=yaml.FullLoader)
            for key in old_inputs.keys():
                exec(f"{key} = \"{old_inputs[key]}\"")

prj_name = project_name
test_exec_meth = input(f"Enter test execution method(ctcli or mup1cc or mup1ct, enter for {test_exec_method}):")
test_exec_method = test_exec_method if test_exec_meth == "" else test_exec_meth
if test_exec_meth not in ["mup1cc","mup1ct","ctcli"]:
    sys.exit("Supported methods are mup1cc,mup1ct,ctcli; Please correct this\n")
if test_exec_method.lower() in ["mup1cc","mup1ct"]:
    sw_pat = input(f"Enter lmstax sw path (enter for {sw_path}):")
    if sw_pat == "":
        sw_pat = sw_path
    if sw_pat == "" or sw_pat == None or sw_pat == "None":
        sys.exit("SW Path is needed, Please correct this\n")
    sids_path = sw_pat.rstrip("/") +"/docs/sids.xml"
    mup1ct_path =  sw_pat.rstrip("/") +"/support/scripts/"
    lmstax_sw_path = sw_pat.rstrip("/") +"/"

if test_exec_method.lower() in ["ctcli"]:
    ct_cli_pat = input(f"Enter lmstax ct cli path (enter for {ct_cli_path})")
    ct_cli_path = ct_cli_path if ct_cli_pat == "" else ct_cli_pat
    if ct_cli_path == "None" or ct_cli_path == "" or ct_cli_path == None:
        sys.exit("ct cli Path is needed, Please correct this\n")

fgen = input(f"Enter the frame generator being used (enter for {fgtype}, '2' for STC or 'None' if don't want to use any FG):")
if fgen == "":
    fgen = fgtype
    testcenter = 1 if eval(fgen) == 2 else None
elif eval(fgen) == 2:
    testcenter = 1
elif fgen == 'None':
    testcenter = 0
else:
    print("Error: wrong input for traffic generator selection\n")
    sys.exit()

if testcenter:
    stcipaddr = input(f"Enter IP address for STC (enter for {stcipaddress}, 'None' for None):")
    if stcipaddr == "":
        stcipaddr = stcipaddress
    if stcipaddr == None:
        testcenter = 0
        sys.exit("STC IP address is not given, Please correct this\n")
if testcenter:
    answer = input(f"Enter ports for STC (zero based:<0-28>) (empty slot counts 2, enter for: {StcPorts}):")
    if answer != "":
        StcPorts = get_range(answer)
    else:
        StcPorts = get_range(StcPorts)

dut_no = input(f"Enter how many DUTs you want to use (enter for {Num_Duts}, 'None' for None):")
if dut_no == "":
    dut_no = Num_Duts
if dut_no == "None" or eval(str(dut_no)) == 0 or type(int(dut_no)) != int:
    sys.exit("No of DUTs given is wrong, Please correct this\n")

for i in range(1,eval(str(dut_no))+1):
    try: eval(f'dutaddress_{i}')
    except NameError: exec(f"dutaddress_{i}= None")
    d = eval(f"dutaddress_{i}")
    exec(f"hwaddr_{i} = input(\"Enter address for DUT {i} (If term srv:<termhubIP:port>) enter for {d} , 'None' for None): \")")
    if eval(f'hwaddr_{i}') == "":
        exec(f"hwaddr_{i} = eval(\"dutaddress_{i}\")")
    if eval(f'hwaddr_{i}') == None:
        sys.exit(f"Please provide the correct IP for DUT {i}, exiting")
    exec(f"DutPorts_{i}_BB"+" = []")
    exec(f"DutPorts_BB_{i}"+" = []")
    DUTports = 0
    try: eval(f'DutPorts_{i}')
    except NameError: exec(f"DutPorts_{i}"+" = {}")
    if len(eval(f'DutPorts_{i}')) == 0 or eval(f'hwaddr_{i}') == "None":
        exec(f'DutPorts_{i}'+" = {}")
        DutPorts = {}
    for j in range(1,eval(str(dut_no))+1):
        if j != i:
            try: eval(f'DutPorts_BB{i}{j}')
            except NameError: exec(f"DutPorts_BB{i}{j}"+" = {}")
if eval(str(dut_no)) > 1:
    DutPorts_BB = DutPorts_BB_1
hwaddr = hwaddr_1
if fgen != 'None':
    for i in range(1,eval(str(dut_no))+1):
        if eval(f'hwaddr_{i}') != 'None':
            display_msg(eval(f'DutPorts_{i}'))
            answer = input(f"Enter ports for DUT {i} connected to traffic generator (Uport type:<1-max>) (enter for: {msg}, 'None' for None):")
            if answer != "":
                if answer != "None":
                    gt_rng = get_range(answer)
                    exec(f"DutPorts_{i} = gt_rng")
                else:
                    exec(f"DutPorts_{i}"+"= {}")
            elif eval(f'DutPorts_{i}') != '{}':
                print(eval(f'DutPorts_{i}'))
                gt_rng = get_range(eval(f'DutPorts_{i}'))
                exec(f"DutPorts_{i} = gt_rng")
            else:
                exec(f"DutPorts_{i} = []")
            if "[" in eval(f'DutPorts_{i}'):
                DUTports = len(eval(eval(f'DutPorts_{i}')))+ DUTports
            else:
                DUTports = len(eval(f'DutPorts_{i}'))+ DUTports
        else:
            try: 
                eval(f'DutPorts_{i}')
                exec(f'DutPorts_{i}'+" = {}")
            except NameError: pass
    DutPorts = DutPorts_1

if testcenter:
    if len(StcPorts) != DUTports:
        sys.exit(f"Tester ports are not equal to DUT ports, \
        Correct this. Configuration file not created.")

for i in range(1,eval(str(dut_no))+1):
    for j in range(1,eval(str(dut_no))+1):
        if j != i:
            if eval(f'hwaddr_{i}') != "None" and eval(f'hwaddr_{j}') != "None":
                display_msg(eval(f'DutPorts_BB{i}{j}'))
                answer = input(f"Enter Back to back ports connected between DUT{i} and DUT{j} (Uport type:<1-max>) (enter for : {msg}, 'None' for None):")
                if answer != "":
                    if answer != "None":
                        print(answer)
                        gt_rng = get_range(answer)
                        exec(f"DutPorts_BB{i}{j} = gt_rng")
                    else:
                        exec(f"DutPorts_BB{i}{j}"+" = {}")
                gt_rng = get_range(eval(f'DutPorts_BB{i}{j}'))
                eval(f"DutPorts_{i}_BB").extend(gt_rng)
                #eval(f"DutPorts_{i}_BB").append(" ")
            else:
                exec(f"DutPorts_BB{i}{j}"+" = {}")
    #in_vl = eval(f"DutPorts_{i}_BB").lstrip().rstrip()
    in_vl = eval(f"DutPorts_{i}_BB")
    exec(f"DutPorts_{i}_BB = in_vl")

pcip = input(f"Enter the termhub PC IP Address (enter for {pc_ip}, 'none' for none)")
if pcip == "":
    pcip = pc_ip

if pcip != "None":
    cred = input(f"Enter PC Username and PC password separated by ':' for accessing the DUTs (enter for '{pc_uname}:{pc_pwd}')")
    if cred != "":
        temp_cred = cred.split(":")
        pc_uname = temp_cred[0]
        pc_pwd = temp_cred[1]

pf_name = input(f"Enter the exb_design_name-lan9662/lan966c/lan9668 (enter for {exb_design_name})")
if pf_name == "":
    pf_name = exb_design_name
if pf_name == None:
     sys.exit("EXB_DESIGN_NAME(Platform detail) is needed, Please correct this\n")

act_val = {}

act_val['project_name'] = prj_name
act_val['test_exec_method'] =  test_exec_method
if test_exec_method in ["mup1ct","mup1cc"]:
    act_val['sids_path'] = sids_path
    act_val['mup1ct_path'] =  mup1ct_path
act_val['sw_path'] = lmstax_sw_path if test_exec_method in ["mup1ct","mup1cc"] else None
if test_exec_method in ["ctcli"]:
    act_val['ct_cli_path'] = ct_cli_path

act_val['fgtype'] = fgen
if testcenter:
    act_val['stcipaddress'] = stcipaddr
    act_val['StcPorts'] = StcPorts
act_val['pc_ip'] = pcip
act_val['pc_uname'] = pc_uname
act_val['pc_pwd'] = pc_pwd
act_val['Num_Duts'] = dut_no
act_val['exb_design_name'] = pf_name

for i in range(1,eval(str(dut_no))+1):
    if eval(f'hwaddr_{i}') != 'None':
        if i == 1: 
            act_val['dutaddress'] = hwaddr
            act_val['DutPorts'] = DutPorts
            #act_val['DutPorts_BB'] = DutPorts_BB
        act_val[f'dutaddress_{i}'] = eval(f'hwaddr_{i}')
        try: 
            eval(f'DutPorts_{i}')
            act_val[f'DutPorts_{i}'] = eval(f'DutPorts_{i}')
            #act_val[f'DutPorts_{i}_BB'] = eval(f"DutPorts_{i}_BB")
            act_val[f'DutPorts_BB_{i}'] = eval(f'DutPorts_{i}_BB')
        except: pass
    for j in range(1,eval(str(dut_no))+1):
        if i != j:
            act_val[f'DutPorts_BB{i}{j}'] = eval(f'DutPorts_BB{i}{j}')

yaml.Dumper.ignore_aliases = lambda *args : True

with open(os.getcwd()+"/../hw_cfg.yaml",'w') as file:
    yaml_output = yaml.dump(act_val, file,sort_keys=False,default_flow_style=False) 
