from common import *
from common_utils import *

class Test_PTP:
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

        for dut_id in range(1,int(Num_Duts)+1):
            dut_sel(dut_id)
            put_exec("startup-config","",DEL_CMD,"",f"Deleting Start-up Config")
            put_exec(DATA['test_inputs'],get_sid_value('SID_SYSTEM_RESTART'),POST_CMD,f"",f"Reloading Device")

    def teardown_method(self):
        pass

    @allure.feature('ptp command validation')
    def test_ptp_command_validation(self, **kwargs):
        ''' This is just to verify 802.1as commands
             NOT Verifying Functionality
        '''
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config",FETCH_CMD)
        put_exec(PTP_COMMON['command_validation'],get_sid_value('SID_PTP_INSTANCE'),PUT_CMD,"Creating 802_1AS with all configuration")
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_DEFAULT_DS_MAX_STEPS_REMOVED': 23}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_MAX_STEPS_REMOVED'),IPATCH_CMD,"0","Changing max steps removed")
        get_exec(get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_MAX_STEPS_REMOVED'),"0","Checking config",FETCH_CMD)
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config after configuration",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_DEFAULT_DS_PRIORITY1': 10}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_PRIORITY1'),IPATCH_CMD,"0","Changing  Priority1")
        get_exec(get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_PRIORITY1'),"0","Checking config",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_DEFAULT_DS_PRIORITY2': 20}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_PRIORITY2'),IPATCH_CMD,"0","Changing  Priority2")
        get_exec(get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_PRIORITY2'),"0","Checking config",FETCH_CMD)
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config after configuration",FETCH_CMD)


        local_copy = {'SID_PTP_INSTANCE_DEFAULT_DS_EXTERNAL_PORT_CONFIG_ENABLE': True}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_EXTERNAL_PORT_CONFIG_ENABLE'),IPATCH_CMD,"0","Changing external port config = True")
        get_exec(get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_EXTERNAL_PORT_CONFIG_ENABLE'),"0","Checking config",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_DEFAULT_DS_INSTANCE_ENABLE': False}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_INSTANCE_ENABLE'),IPATCH_CMD,"0","Changing instance enable = False")
        get_exec(get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_INSTANCE_ENABLE'),"0","Checking config",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_DEFAULT_DS_DOMAIN_NUMBER': 1}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_DOMAIN_NUMBER'),IPATCH_CMD,"0","Changing domain number = 1")
        get_exec(get_sid_value('SID_PTP_INSTANCE_DEFAULT_DS_DOMAIN_NUMBER'),"0","Checking config",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_PORT_PORT_DS_PORT_ENABLE': False}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_PORT_ENABLE'),IPATCH_CMD,"0,1","Changing port-enable = False")
        get_exec(get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_PORT_ENABLE'),"0,1","Checking config",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_PORT_PORT_DS_MEAN_LINK_DELAY_THRESH': 100}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_MEAN_LINK_DELAY_THRESH'),IPATCH_CMD,"0,1","Configuring mean link delay theshold = 100")
        get_exec(get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_MEAN_LINK_DELAY_THRESH'),"0,1","Checking config",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_PORT_PORT_DS_LOG_SYNC_INTERVAL': 2}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_LOG_SYNC_INTERVAL'),IPATCH_CMD,"0,1","Configuring log sync-interval to 2")
        get_exec(get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_LOG_SYNC_INTERVAL'),"0,1","Checking config",FETCH_CMD)
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config after configuration",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_PORT_PORT_DS_SYNC_RECEIPT_TIMEOUT': 2}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_SYNC_RECEIPT_TIMEOUT'),IPATCH_CMD,"0,1","Configuring sync receipt timeout = 2")
        get_exec(get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_SYNC_RECEIPT_TIMEOUT'),"0,1","Checking config",FETCH_CMD)
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config after configuration",FETCH_CMD)


        local_copy = {'SID_PTP_INSTANCE_PORT_PORT_DS_LOG_MIN_PDELAY_REQ_INTERVAL': 1}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_LOG_MIN_PDELAY_REQ_INTERVAL'),IPATCH_CMD,"0,1","Configuring delay req interval to 1")
        get_exec(get_sid_value('SID_PTP_INSTANCE_PORT_PORT_DS_LOG_MIN_PDELAY_REQ_INTERVAL'),"0,1","Checking config",FETCH_CMD)
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config after configuration",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_PORT_TIMESTAMP_CORRECTION_INGRESS_LATENCY': 1}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_PORT_TIMESTAMP_CORRECTION_INGRESS_LATENCY'),IPATCH_CMD,"0,1","Configuring ingress latency to 100")
        get_exec(get_sid_value('SID_PTP_INSTANCE_PORT_TIMESTAMP_CORRECTION_INGRESS_LATENCY'),"0,1","Checking config",FETCH_CMD)
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config after configuration",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_PORT_TIMESTAMP_CORRECTION_EGRESS_LATENCY': 100}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_PORT_TIMESTAMP_CORRECTION_EGRESS_LATENCY'),IPATCH_CMD,"0,1","Configuring egress latency to 100")
        get_exec(get_sid_value('SID_PTP_INSTANCE_PORT_TIMESTAMP_CORRECTION_EGRESS_LATENCY'),"0,1","Checking config",FETCH_CMD)
        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config after configuration",FETCH_CMD)


        local_copy = {'SID_PTP_INSTANCE_PORT_EXTERNAL_PORT_CONFIG_DESIRED_STATE': "master"}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_PORT_EXTERNAL_PORT_CONFIG_DESIRED_STATE'),IPATCH_CMD,"0,1","Configuring desired state to master")
        get_exec(get_sid_value('SID_PTP_INSTANCE_PORT_EXTERNAL_PORT_CONFIG_DESIRED_STATE'),"0,1","Checking config",FETCH_CMD)

        local_copy = {'SID_PTP_INSTANCE_AUTO_PROFILE': "gm"}
        put_exec(local_copy,get_sid_value('SID_PTP_INSTANCE_AUTO_PROFILE'),IPATCH_CMD,"0","Configuring automotive profile to gm")
        get_exec(get_sid_value('SID_PTP_INSTANCE_AUTO_PROFILE'),"0","Checking config",FETCH_CMD)

        put_exec(PTP_COMMON['ltc_config'],get_sid_value('SID_PTP_LTCS'),PUT_CMD,"Checking LTC config")
        get_exec(get_sid_value('SID_PTP_LTCS'),"","Checking LTC config",FETCH_CMD)

        get_exec(get_sid_value('SID_PTP_INSTANCE'),"","Checking PTP config after configuration",FETCH_CMD)
