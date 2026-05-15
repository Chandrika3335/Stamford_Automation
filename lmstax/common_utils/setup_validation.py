from start_end import *

def cmd_status_check(res1):
    RES = "PASS"
    if any([val in res1 for val in ["Error Bad Request","Client Error Not Found", "Failed all parsers"]]):
        RES = "FAIL"
    return RES

def ping_check(dut_id):
    dut_sel(dut_id)
    ping_cmd = f"dr \'{mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} ping\'"
    print(ping_cmd)
    ping_output  = subprocess.getoutput(f"cd {mup1ct_path};{ping_cmd}")
    print(ping_output)
    RES = cmd_status_check(ping_output)
    if RES == "FAIL":
        print("Ping command failed. Please cross-check",ping_cmd,"\n",ping_output)
        sys.exit()
    print(f"***************BUILD INFO on DUT {dut_id}************")
    Version_info = re.search(r"Build\s+(\S+)",ping_output).group(0)
    print(Version_info)
    return Version_info

def port_status_check(dut_id,port,state):
    state_inp = "true" if state == 1 else "false"
    dut_sel(dut_id)
    temp_cmd = "dr \'echo \"{2036:"+state_inp+"}\" | cbor-diag --to bytes >val\'"
    print(temp_cmd)
    port_create_status = subprocess.getoutput(f"cd {mup1ct_path};{temp_cmd}")
    print(port_create_status)
    temp_put_cmd = f"dr \'cat val | {mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} cc put --sid 2036 --key s:{port}\'"
    print(temp_put_cmd)
    port_status_put  = subprocess.getoutput(f"cd {mup1ct_path};{temp_put_cmd}")
    print(port_status_put)
    RES = cmd_status_check(port_status_put)
    if RES == "FAIL":
        print("ERROR:Port %s put operation is failed in dut %s; please cross-check\n"%(port,dut_id))
        sys.exit()
    temp_get_cmd = f"dr \'{mup1ct_path}/mup1ct -w 3 -d termhub://{current_dut_address} cc get --sid 2043 --key s:{port} | cbor-diag\'"
    print(temp_get_cmd)
    time.sleep(3)
    port_status_get  = subprocess.getoutput(f"cd {mup1ct_path};{temp_get_cmd}")
    print(port_status_get)
    RES = cmd_status_check(port_status_get)
    if RES == "FAIL":
        print("ERROR:Port %s is not connected properly in dut %s; please cross-check\n"%(port,dut_id))
        sys.exit()
    port_status_dict = eval(re.sub("_\\d","",port_status_get.split("Success Content\n")[1].replace("_ ","")))
    if port_status_dict[2043] != state:
       print("ERROR:Port status is not correct for port %s in dut %s Expected: %s Actual: %s; please cross-check\n"%(port,dut_id,state,port_status_dict[2043])) 

def dut_sel(inp):
    global current_dut,current_dut_address
    if int(Num_Duts) < inp:
        print(f"\n(dut_sel)Warning - No connection to DUT id- skipping DUT swap")
        return
    print(f"\n(dut_sel)Swapping to DUT {inp}")
    current_dut = inp
    current_dut_address = eval(f'dutaddress_{inp}')

def main():
    for i in range(1,eval(str(Num_Duts))+1):
        print(f"***************PING CHECK on DUT - {i}************")
        ping_check(i)
        print(f"***************TESTER PORTS CHECK ON DUT {i}************")
        for val in eval(f'DutPorts_{i}'):
            port_status_check(i,val,2)
            port_status_check(i,val,1)

if __name__ == "__main__" :
    main()

