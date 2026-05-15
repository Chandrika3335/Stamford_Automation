#########################################-*- mode: tcl; tcl-indent-level: 2 -*-
#                              Copyright Notice:                              #
#                                                                             #
#  This document contains confidential and proprietary information.           #
#  Reproduction or usage of this document, in part or whole, by any means,    #
#  electrical, mechanical, optical, chemical or otherwise is prohibited,      #
#  without written permission from Exbit Technology.                          #
#                                                                             #
#  The information contained herein is protected by Danish and international  #
#  copyright laws.                                                            #
###############################################################################
# $Log: STC.tcl,v $
# Revision 1.36  2018/12/04 15:36:40  vdeep
# Preamble capture fix
#
# Revision 1.35  2018/11/27 11:51:56  vdeep
# Small work around for saving frame without preamble
#
# Revision 1.34  2018/05/18 12:42:47  vdeep
# Small fix to previous preamble capture change
#
# Revision 1.33  2018/04/05 12:15:43  rdash
# fixed the wrong variable name hStreamBlock,vfd1mode & vfd2mode in SmbRun proc
#
# Revision 1.32  2018/04/05 07:06:52  vdeep
#  Bug 24248 - Preamble need to be removed when capturing data using STC
#
# Revision 1.31  2018/02/08 14:50:08  vdeep
# Added support for DSCP field in IP packets
#
# Revision 1.30  2017/12/06 06:11:21  vdeep
# Changes required for DX2 card to work
#
# Revision 1.29  2017/11/02 16:06:43  vdeep
# small fix for frame rate
#
# Revision 1.28  2017/08/04 07:08:29  vdeep
# Added support for L4 traffic in direct mode
#
# Revision 1.27  2017/08/03 14:38:37  vdeep
# Adding IP frame support in direct mode
#
# Revision 1.26  2017/07/25 14:22:16  vdeep
# Added captured frames length read
#
# Revision 1.25  2017/06/13 06:25:33  vdeep
# Adding support for preamble setting
#
# Revision 1.24  2017/02/03 11:33:38  ravikirana
# WaitUntilSmbDone and SmbStop related changes for running Continuous and Burst traffic at a time
#
# Revision 1.23  2017/01/23 07:07:51  ravikirana
# Fixed "analyzerRunning" related in SmbStop proc.
#
# Revision 1.22  2017/01/19 14:03:55  ravikirana
# Added below procs and supporting fixes
# SmbDeleteStream
# SmbDeleteStreamByIndex
# SmbStartStreamByIndex
# SmbStopStreamByIndex
# SmbAddStream
# SmbGetStreamCounters
#
# Revision 1.21  2017/01/12 07:24:49  vdeep
# Fix to configure and start analyzer once
#
# Revision 1.20  2017/01/11 08:39:13  vdeep
# IFG fix to match the new version APIs
#
# Revision 1.19  2016/12/15 10:58:27  vdeep
# Adding support for CFI in VLAN
#
# Revision 1.18  2016/12/09 08:54:00  vdeep
# Commentting out capture filter fix as it is not working
#
# Revision 1.17  2016/12/08 10:18:25  vdeep
# Setting the load for generator too
#
# Revision 1.16  2016/11/17 14:10:54  vdeep
# setting capture filter per port instead of single list
#
# Revision 1.15  2016/11/16 09:48:34  vdeep
# Fix for bug 16407: to delete the capture filters once traffic stops
#
# Revision 1.14  2016/11/07 12:49:27  vdeep
# Fixed another issue in previous check in
#
# Revision 1.13  2016/11/07 11:10:57  vdeep
# Added the missing closing brace
#
# Revision 1.12  2016/11/04 13:43:57  vdeep
# New procedures declaration for all and definition added for few
#
# Revision 1.11  2016/11/04 06:23:07  vdeep
# Removing FCS from custom frame to match SMB lib as SMB expect frame with FCS
#
# Revision 1.10  2016/11/03 13:39:08  vdeep
# Defined 2 dummy procedures tomatch SMB implementation
#
# Revision 1.9  2016/11/03 06:10:55  vdeep
# Turning signature off to match SMB frames
#
# Revision 1.8  2016/05/20 07:00:18  vdeep
# Fixed frame length bug and removed capture filter work around
#
# Revision 1.7  2016/04/14 12:46:08  vdeep
# Added a fix to separate out ethertype for custom frame
#
# Revision 1.6  2015/11/06 13:27:59  mjain
# Fixed BZ #16407 STC capture filter issue
#
# Revision 1.5  2015/06/08 08:12:11  vdeep
# Adding frame length parameter to stream which was missing
#
# Revision 1.4  2015/02/09 10:37:24  vdeep
# Bug#17746 : autoneg not working properly if speed is not passed in d_smb
#
# Revision 1.3  2015/01/12 05:50:52  vdeep
# Added new counters required for some of the scripts
#
# Revision 1.2  2014/08/28 11:01:55  vdeep
# Fixed a bug in autonegotiation in d_smb
#
# Revision 1.1  2014/08/13 08:09:30  vdeep
# First copy of STC direct mode procedures
#
#
###############################################################################

package provide SMB 2.0

namespace eval ::SMB:: {
    variable SmbInfo
    variable SmbPortId
    variable 10g_mode
    variable mode_port
    # Export public commands
    namespace export SMB
    variable SmbInfo_priv


proc ::SMB::SmbCreate {name dutport} {
    variable SmbInfo 
    variable SmbPortId
    global DutPorts DutPorts_2 DutPorts_3 DutPorts_4 dutPortNames 
    if {[info exists DutPorts_2]} {
      foreach p $DutPorts_2 {
        if {[lsearch $DutPorts $p] == -1} {
          lappend DutPorts $p
        }
      }
    }

    if {[info exists DutPorts_3]} {
      foreach p $DutPorts_3 {
        if {[lsearch $DutPorts $p] == -1} {
          lappend DutPorts $p
        }
      }
    }

    if {[info exists DutPorts_4]} {
      foreach p $DutPorts_4 {
        if {[lsearch $DutPorts $p] == -1} {
          lappend DutPorts $p
        }
      }
    }

    # NEXT, Check the name
    if {"" != [info command SMB::$name]} {
        return -code error  "command name \"$name\" already exists"
    }

    # NEXT, Initilize the configuration
    if {![info exists SmbInfo($name-DutPort)]} {
        lappend SmbPortId $name
    }
    set SmbInfo($name-DutPort) $dutport
    set dutPortNames($dutport) $name
    SMB::SmbSetDefaultConfig $name

    # NEXT, Create the object.
    proc ::SMB::$name {method args}  "::SMB::SmbMethods $name \$method \$args"

    return $name
}

proc ::SMB::all {method args} {
  variable SmbPortId
  ::SMB::SmbMethods all $method $args
}

proc ::SMB::SmbMethods {names method argList} {
  variable SmbInfo 
  variable SmbPortId

#      puts "running name/method/args:$names $method $argList"

  switch -exact -- $method {    
    SmbSetInterBurstGap  -
    SmbSetRandomFrameSize -
    SmbSetMinRandomLength -
    SmbSetMaxRandomLength -
    SmbSetSmacMode -
    SmbSetDmacMode -
    SmbSetSmacCycleCount -
    SmbSetDmacCycleCount -
    SmbSetIfg -
    SmbSetFlowControl -
    SmbSetCrc -
    SmbSetRandomBackground -
    SmbSetFrameLength -
    SmbSetVFD3 -
    SmbSetVFD3Background -
    SmbSetAlternate -
    SmbSetAlternateLength -
    SmbSetAlternateCrc -
    SmbSetAlternateBackground -
    SmbSetRandomIfg -
    SmbSetMinRandomIfg -
    SmbSetMaxRandomIfg -
    ExpectTrigger -
    ExpectReceived -
    ExpectFrames -
    ExpectPort -
    TestResult -
    SmbSetBackgroundRepeat -
    SmbSetTriggerOffset -
    SmbCapturePreamble -
    SmbSetVlan -
    SmbSetVlan2 -
    SmbSetVlanTagId -
    SmbSetVlanTagId2 -
    SmbSetVlanPrio -
    SmbSetVlanPrio2 -
    SmbSetVlanCfi -
    SmbSetVlanCfi2 -
    SmbSetPreamble -
    SmbSetIPVer -
    SmbSet1588Clock -
    SmbSetSrcIP -
    SmbSetDestIP -
    SmbSetSIPPrefixLen -
    SmbSetDIPPrefixLen -
    SmbSetIPGateway -
    SmbSetIPHopLimit -
    SmbSetIPDscp -
    SmbSetL4Prot -
    SmbSetL4SrcPort -
    SmbSetL4DestPort -
    SmbSetEthIFSourceMac -
    SmbSetIpv6IFAddress -
    SmbSetIpv6IFGateway -
    SmbSetIpv6IFLinkLocalAdd -
    SmbSetDhcpv6PreferredLifetime -
    SmbSetDhcpv6ValidLifetime -
    SmbSetDhcpv6RebindingTimePercent -
    SmbSetDhcpv6RenewalTimePercent -
    SmbSetDhcpv6StartIpList -
    SmbSetDhcpv6HostAddrStep -
    SmbSetDhcpv6PrefixLength -
    SmbSetDhcpv6NetworkCount -
    SmbSetDhcpv6AddrIncrement -
    SmbSetDhcpv6MsgOptionType -
    SmbSetDhcpv6MsgOptionPayload -
    SmbDeviceIPAddress -
    SmbDeviceIPv6Address -
    SmbDevicePrefixLen -
    SmbDeviceGateway -
    SmbDeviceIPv6Gateway -
    SmbDeviceIPv6GatewayStep -
    SmbDeviceIPv6AddrStep -
    SmbDeviceSrcMac -
    SmbDeviceVlan -
    SmbDeviceVlanPrio -
    SmbDelayMechanism -
    SmbStepMode -
    SmbEncap -
    SmbLogAnnounceInterval -
    SmbLogMinDelayRequestInterval -
    SmbLogSyncInterval -
    SmbClockAccuracy -
    SmbClockIdentity -
    SmbClockClass -
    SmbPriority1 -
    SmbPriority2 -
    SmbDevicePingPkts -
    ExpectLoss { 
      if {$names == "all"} {
	set names $SmbPortId
      }
      foreach name $names {
	set SmbInfo($name-$method) $argList 
      }
    }
    SmbSetDmac -
    SmbSetSmac {
      if {$names == "all"} {
        set names $SmbPortId
      }
      foreach name $names {
        set SmbInfo($name-$method) [BuildMac3 $argList]
      }
    }
    SmbSetTrigger {
      if {$names == "all"} {
	set names $SmbPortId
      }
      foreach name $names {
	set SmbInfo($name-$method) [BuildMac2 $argList]
      }
    }	
    SmbCheckTestStatus -
    SmbGetValue - 
    SmbVerifyExpect -
    SmbExpect -
    SmbSetBurst -
    SmbSetMultiBurst -
    SmbDumpArray -
    SmbDumpCounters -
    SmbSendTo -
    SmbSetStandardMultiBurst -
    SmbSetUtil -
    SmbSetFrameRate -
    SmbSetBackground -
    SmbGetCounters -
    SmbStartCapture -
    SmbGetCapturedFrames -
	SmbClearCaptureData -
    SmbRunBurst -	
    SmbRunContMultiBurst -
    SmbRunMultiBurst -
    SmbRunCont -
    SmbStop -
    SmbClearCounters -
    SmbApply -
    SmbAddStream -
    SmbGetStreamNext -
    SmbDeleteStream -
    SmbDeleteStreamByIndex -
    SmbStartStreamByIndex -
    SmbStopStreamByIndex -
    SmbUpdateStreamblock -
    SmbSetSchedulingMode -
    SmbCreateDhcpv6Server -
    SmbDeleteDhcpv6Server -
    SmbStartDhcpv6Server -
    SmbStopDhcpv6Server -
    SmbGetDhcpv6ServerStats -
    SmbSetTxMode -
    SmbTxStreamName -
    SmbAddDevice -
    SmbDeviceStart -
    SmbDeviceStop -
    Smb1588ClockState -
    SmbDeviceDelete -
    SmbStartArpDevice -
    SmbPingDevice -
    SmbSetDefaultConfig {
      if {[catch "$method $names $argList"  result]} {
	regsub -- "$method" $result  "$names $method" result
	return -code error $result
      } else {
	return $result
      }
    }
    default {
      puts "\"$names $method\" is not defined"
      exit
    }
  }
}


proc ::SMB::SmbSendTo {src dest} {
    variable SmbInfo
    set SmbInfo($src-SmbSetDmac) $SmbInfo($dest-SmbSetSmac) 

    if {$SmbInfo($dest-ExpectPort) == 0} { 
	set SmbInfo($dest-ExpectPort) $src
    } else {
	lappend SmbInfo($dest-ExpectPort) $src
    }

    set SmbInfo($dest-ExpectFrames) [bigcalc $SmbInfo($dest-ExpectFrames) + $SmbInfo($src-SmbSetBurst)]    
}

proc ::SMB::SmbSetBurst {name TxBurst} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
	set name $SmbPortId
    }
    foreach portname $name {
	if {$TxBurst > 0} {
	    set SmbInfo($portname-SmbSetTxActive) 1
	} else {
	    set SmbInfo($portname-SmbSetTxActive) 0
	}
	set SmbInfo($portname-SmbSetBurst) $TxBurst
    }
}

proc ::SMB::SmbApply {name} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
	set name $SmbPortId
    }
    foreach portname $name {
      set SmbInfo($portname-SmbApply) 1
    }
  SMB::SmbRun $name 0
}

proc ::SMB::SmbSetUtil {name Util} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set SmbInfo($portname-SmbSetUtil) $Util
    }

}

proc ::SMB::SmbSetFrameRate {name frameRate} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set SmbInfo($portname-SmbSetFrameRate) $frameRate
    }

}

proc ::SMB::SmbExpect {name {from_name ""}} {
    variable SmbInfo
    variable SmbPortId
    global GIG_CONTINUOUS_MODE
 
    if {$name == "pair"} {
	for {set i 0} {$i < [llength $SmbPortId]} {incr i} {
	    set Src [lindex $SmbPortId $i]
	    if {$i%2} {
		SMB::$Src SmbExpect [lindex $SmbPortId [expr $i-1]]
	    } else {
		SMB::$Src SmbExpect [lindex $SmbPortId [expr $i+1]]
	    }
	}
    } elseif {$name == "loop"} {
	foreach name $SmbPortId {
	    SMB::$name SmbExpect $name
	}
    } else {
	if {$SmbInfo($name-ExpectPort) == 0} { 
	    set SmbInfo($name-ExpectPort) $from_name 
	} else {
	    lappend SmbInfo($name-ExpectPort) $from_name
	}
	set SmbInfo($name-SmbSetDmac) [BuildMac4 $SmbInfo($from_name-DutPort)]
	
    }
}

proc ::SMB::SmbExpectFrameloss {names loss} {
    variable SmbInfo
    variable SmbPortId

    if {$names == "all"} {
	set names $SmbPortId
    }

    foreach name $names {
	set SmbInfo($name-ExpectLoss) $loss
    }
}

proc ::SMB::SmbCheckTestStatus {names} {
  variable SmbInfo
  variable SmbPortId
  return $SmbInfo($names-TestResult)
}

proc ::SMB::SmbTxStreamFrameRate {name stream} {
    variable SmbInfo
    variable SmbInfo_priv

    if {$name == "all"} {
        htEcho 1 "'all' not supported"
        return 0
    }
    if {![info exist SmbInfo($name-SmbTxStreamFrameRate)]} {
        htEcho 1 "'$name' does not exist"
        return 0
    }
    if {$SmbInfo($name-SmbStreamIndex) == 0} {
        htEcho 1 "No TX-streams exist"
        return 0
    }

    set txStream_index [lsearch $SmbInfo_priv($name-SmbTxStreamsData) $stream]
    if {$txStream_index != ""} {
        return [lindex $SmbInfo_priv($name-SmbTxStreamsData) [expr $txStream_index + 2] ]
    }
}

proc ::SMB::SmbCntTxStreamFrames {name stream} {
    variable SmbInfo
    variable SmbInfo_priv

    if {$name == "all"} {
        htEcho 1 "'all' not supported"
        return 0
    }
    if {![info exist SmbInfo($name-SmbCntTxStreamFrames)]} {
        htEcho 1 "'$name' does not exist"
        return 0
    }
    if {$SmbInfo($name-SmbStreamIndex) == 0} {
        htEcho 1 "No TX-streams exist"
        return 0
    }

    set txStream_index [lsearch $SmbInfo_priv($name-SmbTxStreamsData) $stream]
    if {$txStream_index != ""} {
        return [lindex $SmbInfo_priv($name-SmbTxStreamsData) [expr $txStream_index + 1] ]
    }
}

proc ::SMB::SmbTxStreamName {name stream} {
    variable SmbInfo
    variable SmbInfo_priv

    if {$name == "all"} {
        htEcho 1 "'all' not supported"
        set SmbInfo($name-SmbTxStreamName) 0
    }

    if {![info exist SmbInfo($name-SmbTxStreamName)]} {
        htEcho 1 "'$name' does not exist"
    }

    if {$SmbInfo($name-SmbStreamIndex) == 0} {
        htEcho 1 "No TX-streams exist"
        set SmbInfo($name-SmbTxStreamName) 0
    }

    set txStream_index [lsearch $SmbInfo_priv($name-SmbTxStreamsData) $stream]

    if {$txStream_index != ""} {
        set SmbInfo($name-SmbTxStreamName) [lindex $SmbInfo_priv($name-SmbTxStreamsData) [expr $txStream_index + 3] ]
    }
}

proc ::SMB::SmbTxStreamBitRate {name stream} {
    variable SmbInfo
    variable SmbInfo_priv

    if {$name == "all"} {
        htEcho 1 "'all' not supported"
        return 0
    }
    if {![info exist SmbInfo($name-SmbTxStreamBitRate)]} {
        htEcho 1 "'$name' does not exist"
        return 0
    }
    if {$SmbInfo($name-SmbStreamIndex) == 0} {
        htEcho 1 "No TX-streams exist"
        return 0
    }

    set txStream_index [lsearch $SmbInfo_priv($name-SmbTxStreamsData) $stream]
    if {$txStream_index != ""} {
        return [lindex $SmbInfo_priv($name-SmbTxStreamsData) [expr $txStream_index + 4] ]
    }
}

proc ::SMB::SmbGetValue {name member {prm none}} {
    variable SmbInfo

    if {$member == "SmbCntTxStreamFrames" || $member == "SmbTxStreamFrameRate" || $member == "SmbTxStreamBitRate"} {
        return [SMB::$member $name $prm]
    } else {
        return $SmbInfo($name-$member)
    }
}

proc ::SMB::SmbDumpCounters {id} {
    variable SmbInfo
    variable SmbPortId

    foreach element [lsort [array names SmbInfo]] {
        if {$id != "all"} {
            if {![regexp $id $element]} {
                continue
            }
        }
        if {[regexp SmbCnt $element]} {
            htEcho 1 [format {%-30s%-30s} "$element" ":$SmbInfo($element)"]
        }
    }
}

proc ::SMB::SmbDumpStreamCounters {id} {
    variable SmbInfo
    variable SmbPortId

    foreach element [lsort [array names SmbInfo]] {
        if {$id != "all"} {
            if {![regexp $id $element]} {
                continue
            }
        }
        if {[regexp SmbCntStream $element]} {
            htEcho 1 [format {%-30s%-30s} "$element" ":$SmbInfo($element)"]
        }
    }
}

proc ::SMB::SmbVerifyExpect {{ports all} {verbose 1}} {
  variable SmbInfo 
  variable SmbPortId
  set Verdict 1

  if {$ports == "all"} {
    set ports $SmbPortId
  }

  if {$verbose} {
    set Error "Error:"
  } else {
    set Error ""
  }
  
  foreach portname $ports {
      if {$SmbInfo($portname-ExpectReceived)} {
	lappend VerifCnt "SmbCntRxFrames"
	set cntdesc(SmbCntRxFrames) "Frames"
      }
    if {$SmbInfo($portname-ExpectTrigger)} {
      lappend VerifCnt "SmbCntRxTrigger"
      set cntdesc(SmbCntRxTrigger) "Triggers"
    }

    if {$SmbInfo($portname-SmbCntRxCRC) > 0} {
      htEcho 1 "$Error DutPort:$SmbInfo($portname-DutPort).  Received $SmbInfo($portname-SmbCntRxCRC) CRC errors. "
      set Verdict 0
    }

    foreach rxcnt $VerifCnt {
      set expectedframes [SmbFindExpected $SmbInfo($portname-ExpectPort) $SmbInfo($portname-ExpectFrames)]
      if {$SmbInfo($portname-ExpectLoss) == 0} {       		
	if {$expectedframes == $SmbInfo($portname-$rxcnt)} {
	  set SmbInfo($portname-TestResult) 1
	  htEcho 1 "DutPort:[format "%2s" $SmbInfo($portname-DutPort)] Expected $cntdesc($rxcnt):$expectedframes\t Actual received:$SmbInfo($portname-$rxcnt) - Ok"
	} else {
	  set losscnt [bigcalc $expectedframes - $SmbInfo($portname-$rxcnt)]
	  set actualloss [format "%.8f" [bigcalc 100.0 * $losscnt / $expectedframes]]
	  set SmbInfo($portname-TestResult) 0
	    htEcho 1 "$Error DutPort:[format "%2s" $SmbInfo($portname-DutPort)] Expected $cntdesc($rxcnt):$expectedframes\t Actual received:$SmbInfo($portname-$rxcnt) \tFrameloss:$actualloss%"  
	  set Verdict 0
	  
	}	
      } else {
	set losscnt [bigcalc $expectedframes - $SmbInfo($portname-$rxcnt)]
	if {$expectedframes != 0} {
	  set actualloss [format "%.2f" [bigcalc 100.0 * $losscnt / $expectedframes]]
	} else {
	  set actualloss -1
	}
	if {$actualloss == -1} {
	  htEcho 1  "$Error DutPort:[format "%2s" $SmbInfo($portname-DutPort)] Expected $cntdesc($rxcnt):$expectedframes\t Actual received:$SmbInfo($portname-$rxcnt)\t Frameloss:$actualloss% (Why expect frameloss when expecting 0 frames?)" 
	  set Verdict 0
	} elseif {$actualloss < 0 } {
	  htEcho 1  "$Error DutPort:[format "%2s" $SmbInfo($portname-DutPort)] Expected $cntdesc($rxcnt):$expectedframes\t Actual received:$SmbInfo($portname-$rxcnt)\t Frameloss:$actualloss%"
	  set Verdict 0
	} elseif {$actualloss > $SmbInfo($portname-ExpectLoss)} {
	  htEcho 1  "$Error DutPort:[format "%2s" $SmbInfo($portname-DutPort)] Expected $cntdesc($rxcnt):$expectedframes\t Actual received:$SmbInfo($portname-$rxcnt)\t Frameloss:$actualloss%"
	  set SmbInfo($portname-TestResult) 0
	  set Verdict 0
	} else {
	  htEcho 1  "DutPort:[format "%2s" $SmbInfo($portname-DutPort)] Expected $cntdesc($rxcnt):$expectedframes\t Actual received:$SmbInfo($portname-$rxcnt)\t Frameloss:$actualloss% - Ok"
	  set SmbInfo($portname-TestResult) 1
	}
      }
    }
    unset VerifCnt
    
  }
  return $Verdict
}

proc SmbFindExpected {ports expectedframes} {
  variable SmbInfo
  set total 0
  # if expect port is not defined then return the expected frame value.
  if {$ports == 0} {return $expectedframes}
  foreach name $ports {
    if {$SmbInfo($name-SmbSetTxMode) == 1} {
      set total [bigcalc $total + $SmbInfo($name-SmbSetBurst)]
    } elseif {$SmbInfo($name-SmbSetTxMode) == 2} {
      set total [bigcalc $total + $SmbInfo($name-SmbSetBurst) * $SmbInfo($name-SmbSetMultiBurst)]
    } else {
      set total [bigcalc $total + $SmbInfo($name-SmbCntTxFrames)]
    }
  }
  return $total
}


proc ::SMB::SmbDumpArray {} {
    variable SmbInfo
    foreach element [lsort [array names SmbInfo]] {	
	if {[regexp {([a-zA-Z0-9]+)-DutPort} $element match portid]} {
	    puts "\n$portid:"
	    puts "$element: $SmbInfo($element) " 
	} else {
	    puts "$element: $SmbInfo($element) " 
	}	
    }    
}

proc ::SMB::SmbSetDefaultConfig {{names all}}  {
    variable SmbInfo 
    variable SmbInfo_priv
    variable SmbPortId

    if {$names == "all"} {
	set ports $SmbPortId
    } else {
	set ports $names
    }
    foreach name $ports {
	set SmbInfo($name-SmbSetTxActive) 0
	set SmbInfo($name-SmbSetSpeed) 1000
	set SmbInfo($name-SmbSetDuplex) FDX
	set SmbInfo($name-SmbSetTxMode) 1
	set SmbInfo($name-SmbSetSmacMode) static
	set SmbInfo($name-SmbSetDmacMode) static
	set SmbInfo($name-SmbSetSmacCycleCount) 0
	set SmbInfo($name-SmbSetDmacCycleCount) 0
	set SmbInfo($name-SmbSetMultiBurst) 0
	set SmbInfo($name-SmbSetInterBurstGap) 0 
	set SmbInfo($name-SmbSetRandomFrameSize) 0
	set SmbInfo($name-SmbSetMinRandomLength) 60
	set SmbInfo($name-SmbSetMaxRandomLength) 1514
	set SmbInfo($name-SmbSetIfg) 96
	set SmbInfo($name-SmbSetUtil) 100
        set SmbInfo($name-SmbSetFrameRate) 0
	set SmbInfo($name-SmbSetFlowControl) 0
	set SmbInfo($name-SmbSetCrc) 0
	set SmbInfo($name-SmbSetRandomBackground) 0
	set SmbInfo($name-SmbSetBackground) 0
        set SmbInfo($name-SmbSetBackgroundRepeat) 0
	set SmbInfo($name-SmbSetFrameLength) 64
	set SmbInfo($name-SmbSetBurst) 0
	set SmbInfo($name-SmbSetVFD3) 0
	set SmbInfo($name-SmbSetVFD3Background) 0
	set SmbInfo($name-SmbSetAlternate) 0
	set SmbInfo($name-SmbSetAlternateLength) 64
	set SmbInfo($name-SmbSetAlternateCrc) 0
	set SmbInfo($name-SmbSetAlternateBackground) 0
	set SmbInfo($name-SmbSetRandomIfg) 0
	set SmbInfo($name-SmbSetMinRandomIfg) 0
	set SmbInfo($name-SmbSetMaxRandomIfg) 0
	set SmbInfo($name-SmbSetDmac) [BuildMac3 "ff-ff-ff-ff-ff-ff"]
	set SmbInfo($name-SmbSetSmac) [BuildMac4 $SmbInfo($name-DutPort)]
        set SmbInfo($name-SmbCapturePreamble) 0
        set SmbInfo($name-SmbSetVlan) 0
        set SmbInfo($name-SmbSetVlan2) 0
        set SmbInfo($name-SmbSetVlanPrio) 0
        set SmbInfo($name-SmbSetVlanPrio2) 0
        set SmbInfo($name-SmbSetVlanCfi) 0
        set SmbInfo($name-SmbSetVlanCfi2) 0
        set SmbInfo($name-SmbSetVlanTagId) 8100
        set SmbInfo($name-SmbSetVlanTagId2) 8100
        set SmbInfo($name-SmbSetIPVer) 1
        set SmbInfo($name-SmbSetSrcIP) "192.85.1.2"
        set SmbInfo($name-SmbSetDestIP) "192.0.0.1"
        set SmbInfo($name-SmbSetSIPPrefixLen) 24
        set SmbInfo($name-SmbSetDIPPrefixLen) 24
        set SmbInfo($name-SmbSetIPGateway) "192.85.1.1"
        set SmbInfo($name-SmbSetIPHopLimit) 255
        set SmbInfo($name-SmbSetIPDscp) 0
        set SmbInfo($name-SmbSetL4Prot) "None"
        set SmbInfo($name-SmbSetL4SrcPort) 1024
        set SmbInfo($name-SmbSetL4DestPort) 1024
        set SmbInfo($name-SmbSetEthIFSourceMac) "00:10:94:00:00:01"
        set SmbInfo($name-SmbSetIpv6IFAddress) "2001::2"
        set SmbInfo($name-SmbSetIpv6IFGateway) "2001::1"
        set SmbInfo($name-SmbSetIpv6IFLinkLocalAdd) "fe80::1"
        set SmbInfo($name-SmbSetDhcpv6PreferredLifetime) 604800
        set SmbInfo($name-SmbSetDhcpv6ValidLifetime) 2592000
        set SmbInfo($name-SmbSetDhcpv6RebindingTimePercent) 80
        set SmbInfo($name-SmbSetDhcpv6RenewalTimePercent) 50
        set SmbInfo($name-SmbSetDhcpv6StartIpList) "2000::1"
        set SmbInfo($name-SmbSetDhcpv6HostAddrStep) "::1"
        set SmbInfo($name-SmbSetDhcpv6PrefixLength) 64
        set SmbInfo($name-SmbSetDhcpv6NetworkCount) 1
        set SmbInfo($name-SmbSetDhcpv6AddrIncrement) 1
        set SmbInfo($name-SmbSetDhcpv6MsgOptionType) 0
        set SmbInfo($name-SmbSetDhcpv6MsgOptionPayload) ""
	set SmbInfo($name-SmbSetTrigger) [BuildMac1 $SmbInfo($name-DutPort)]
	set SmbInfo($name-SmbSetTriggerOffset) 0
        set SmbInfo($name-SmbSetPreamble) "55555555555555d5"
	set SmbInfo($name-SmbApply) 0
	set SmbInfo($name-ExpectTrigger) 1
	set SmbInfo($name-ExpectReceived) 0
	set SmbInfo($name-ExpectFrames) 0
	set SmbInfo($name-ExpectPort) 0
	set SmbInfo($name-TestResult) 0
	set SmbInfo($name-ExpectLoss) 0
	set SmbInfo($name-SmbCntTxFrames) 0
	set SmbInfo($name-SmbCntRxFrames) 0        
	set SmbInfo($name-SmbCntRxCollision) 0
	set SmbInfo($name-SmbCntRxTrigger) 0
	set SmbInfo($name-SmbCntRxBytes) 0
	set SmbInfo($name-SmbCntRxBytesRate) 0
	set SmbInfo($name-SmbCntTxGenBitRate) 0
	set SmbInfo($name-SmbCntTxBytes) 0
	set SmbInfo($name-SmbCntRxCRC) 0
	set SmbInfo($name-SmbCntRxOversize) 0
	set SmbInfo($name-SmbCntRxUndersize) 0	    
    set SmbInfo($name-SmbStreamIndex) 0
    set SmbInfo($name-SmbCntRxStreamTxPort) 0
    set SmbInfo($name-SmbCntRxStreamId) 0
    set SmbInfo($name-SmbCntTxStreamFrames) 0
    set SmbInfo($name-SmbCntRxStreamFrames) 0
    set SmbInfo($name-SmbCntRxStreamMinLatency) 0
    set SmbInfo($name-SmbCntRxStreamMaxLatency) 0
    set SmbInfo($name-SmbCntRxStreamAvgLatency) 0
    set SmbInfo($name-SmbTxStreamFrameRate) 0
    set SmbInfo($name-SmbRxStreamFrameRate) 0
    set SmbInfo($name-SmbTxStreamBitRate) 0
    set SmbInfo($name-SmbCapture) {}
    set SmbInfo($name-SmbCaptureTimeStamp) {}
    set SmbInfo($name-SmbCaptureFrameLength) {}
    set SmbInfo($name-SmbSetSchedulingMode) 0
    set SmbInfo($name-SmbTxStreamName) 0

    set SmbInfo($name-SmbDeviceCount) 1;
    set SmbInfo($name-SmbDeviceIPAddress) "192.85.1.2";
    set SmbInfo($name-SmbDeviceAddrStep) "0.0.0.1";
    set SmbInfo($name-SmbDevicePrefixLen) 24;
    set SmbInfo($name-SmbDeviceGateway) "192.85.1.1";
    set SmbInfo($name-SmbDeviceGatewayMac) "00:00:01:00:00:01";
    set SmbInfo($name-SmbDeviceGatewayStep) "0.0.0.1";
    set SmbInfo($name-SmbDeviceIPv6Address) "2001::2";
    set SmbInfo($name-SmbDeviceIPv6Gateway) "2001::1";
    set SmbInfo($name-SmbDeviceIPv6AddrStep) "0:0:0:0:0:0:0:1";
    set SmbInfo($name-SmbDeviceIPv6GatewayStep) "0:0:0:0:0:0:0:1";
    set SmbInfo($name-SmbDeviceSrcMac) "00:10:94:00:a0:01";
    set SmbInfo($name-SmbDeviceSrcMacStep) "00:00:00:00:00:01";
    set SmbInfo($name-SmbDeviceVlan) 0;
    set SmbInfo($name-SmbDeviceVlanIDStep) 1;
    set SmbInfo($name-SmbDeviceVlanPrio) 0;
    set SmbInfo($name-SmbDevicePingPkts) 1;
    set SmbInfo($name-AnnounceReceiptTimeout) 3;
    set SmbInfo($name-SmbClockAccuracy) "LESS_001_0US";
    set SmbInfo($name-SmbClockClass) 248;
    set SmbInfo($name-SmbClockIdentity) "0x0000000000000011";
    set SmbInfo($name-SmbConfigCorrectionField) "FALSE";
    set SmbInfo($name-SmbCustomClockAccuracy) 35;
    set SmbInfo($name-SmbDelayMechanism) "REQUEST_RESPONSE";
    set SmbInfo($name-SmbDelayRequestCorrectionField) 0;
    set SmbInfo($name-SmbDelayResponseCorrectionField) 0;
    set SmbInfo($name-SmbDomainNum) 0;
    set SmbInfo($name-SmbEnableUnicastNegotiation) "FALSE";
    set SmbInfo($name-SmbEncap) "UDP_IPV4"; 
    set SmbInfo($name-SmbMessagingMode) "MULTICAST"; 
    set SmbInfo($name-SmbFollowUpCorrectionField) 0; 
    set SmbInfo($name-SmbFrequencyTraceable) "FALSE"; 
    set SmbInfo($name-SmbLogAnnounceInterval) 1;
    set SmbInfo($name-SmbLogMinDelayRequestInterval) -1;
    set SmbInfo($name-SmbLogSyncInterval) -1;
    set SmbInfo($name-SmbMasterClockSelectionMethod) "BMCA";
    set SmbInfo($name-SmbPortNum) 1;
    set SmbInfo($name-SmbPriority1) 128;
    set SmbInfo($name-SmbPriority2) 128;
    set SmbInfo($name-SmbScaleMode) "NORMAL";
    set SmbInfo($name-SmbSlaveOnly) "FALSE";
    set SmbInfo($name-SmbStepMode) "TWO_STEP";
    set SmbInfo($name-SmbSyncCorrectionField) 0;
    set SmbInfo($name-SmbTimeSrc) "INTERNAL_OSCILLATOR";
    set SmbInfo($name-SmbTimeTraceable) "FALSE";
    set SmbInfo($name-SmbSet1588Clock) 0;

    # Private
    set SmbInfo_priv($name-SmbTxStreamsData) ""
    set SmbInfo_priv($name-SmbRxStreamsData) {}
    set SmbInfo_priv($name-SmbRxStreamsData_clear) {}
    set SmbInfo_priv($name-SmbRxStreamIndex) 0
    set SmbInfo_priv(global-SmbStreamEnabled) 0
    set SmbInfo_priv(global-SmbHistogram) 0
    }
    set 10g_mode "LAN"
    set mode_port "all"
}

proc BuildMac1 {mac} {
    set smbmac {0x00 0x00 0x00 0x00 0x01}
    lappend smbmac 0x[format %02x $mac]
}

proc BuildMac2 {mac} {
  set mac [split $mac -]
  if {[llength $mac] != 6} {
    htEcho 1 "(SMB)Please use the MAC format 'xx-xx-xx-xx-xx-xx' (not:$mac)"
    return
  }
  foreach byte $mac { lappend smbmac 0x$byte }
  return $smbmac
}

proc BuildMac3 {mac} {
  set mac [split $mac -]
  if {[llength $mac] != 6} {
    htEcho 1 "(SMB)Please use the MAC format 'xx-xx-xx-xx-xx-xx' (not:$mac)"
    return
  }
  foreach byte $mac {lappend smbmac $byte }
  set returnmac [join $smbmac ":"]
  return $returnmac
}

proc BuildMac4 {mac} {
    set smbmac {00:00:00:00:01}
    append smbmac ":" [format %02x $mac]
}

proc BuildMac5 {mac} {
    set mac [split $mac :]
    set tempmac [lrange $mac 2 end]
    set returnmac ""
    foreach value $tempmac {append returnmac $value}
    return $returnmac
}

proc dec2bin {int} {
    set returnbin ""
    while {$int > 0} {
        set returnbin [expr $int % 2]$returnbin
        set int [expr $int/2]
    }
    if {$returnbin == ""} {
        set returnbin 0
    }
    return $returnbin
}

proc bin2dec bin {
    if {$bin == 0} {
        return 0
    } elseif {[string match -* $bin]} {
        set sign -
        set bin [string range $bin[set bin {}] 1 end]
    } else {
        set sign {}
    }
    return $sign[expr 0b$bin]
}

proc SetArrayValue {name method value} {
    variable SmbInfo 
    variable SmbPortId

    if {$name == "all"} {
	set name $SmbPortId
    }

    foreach portname $name {
      set SmbInfo($portname-$method) $value
    }
}

proc SetExponent {num exp} {
  set result $num
  while {$exp > 1} {
    set result [expr $result * $num]
    set exp [expr $exp - 1]
  }
  return $result
}

proc ::SMB::SmbClearCounters {{name all}} {
  variable SmbInfo
  variable SmbPortId
  variable SmbInfo_priv
  global SBPort
  
  if {$name == "all"} {
    set name $SmbPortId
  }

  htEcho 1 "(STC)Clearing counters"
  foreach portname $name {
    set portIndex [lindex $SBPort($SmbInfo($portname-DutPort)) 3]
    lappend SmbInfo_priv($portname-SmbRxStreamsData_clear) $SmbInfo_priv($portname-SmbRxStreamsData)
    stc::perform ResultsClearAll -PortList $portIndex
  } 
}

proc ::SMB::SmbSetSmacCycleCount {{name all} {count 1}} {
  variable SmbInfo
  variable SmbPortId
  
  if {$names == "all"} {
    set names $SmbPortId
  }
  
  foreach portname $names {
    set SmbInfo($portname-SmbSetSmacCycleCount) $count
  } 
}

proc ::SMB::SmbSetDmacCycleCount {{name all} {count 1}} {
  variable SmbInfo
  variable SmbPortId
  
  if {$names == "all"} {
    set names $SmbPortId
  }
  
  foreach portname $names {
    set SmbInfo($portname-SmbSetDmacCycleCount) $count
  } 
}

proc ::SMB::SmbSetSmacMode {{name all} {mode static}} {
  variable SmbInfo
  variable SmbPortId
  
  if {$names == "all"} {
    set names $SmbPortId
  }
  
  if {$mode == "static" || $mode == "incr" || $mode == "decr" || $mode == "random"} {
    foreach portname $names {
      set SmbInfo($portname-SmbSetSmacMode) $mode
    } 
  }
}

proc ::SMB::SmbSetDmacMode {{name all} {mode static}} {
  variable SmbInfo
  variable SmbPortId
  
  if {$names == "all"} {
    set names $SmbPortId
  }
  
  if {$mode == "static" || $mode == "incr" || $mode == "decr" || $mode == "random"} {
    foreach portname $names {
      set SmbInfo($portname-SmbSetDmacMode) $mode
    } 
  }
}

proc ::SMB::SmbRunCont {{names all}} {
    variable SmbInfo
    variable SmbPortId

    if {$names == "all"} {
	set names $SmbPortId
    }

    foreach portname $names {
      set SmbInfo($portname-SmbSetTxMode) 0      
    }

    SMB::SmbRun $names 0
}

proc ::SMB::SmbRunMultiBurst {{names all}} {
    variable SmbInfo
    variable SmbPortId

    if {$names == "all"} {
	set names $SmbPortId
    }

    foreach portname $names {
      set SmbInfo($portname-SmbSetTxMode) 2
    }

    SMB::SmbRun $names
}

proc ::SMB::SmbRunContMultiBurst {{names all}} {
  variable SmbInfo
  variable SmbPortId
 
  if {$names == "all"} {
    set names $SmbPortId
  }
 
  foreach portname $names {
    set SmbInfo($portname-SmbSetTxMode) 3
  }
  
  SMB::SmbRun $names 0
}

proc ::SMB::SmbRunBurst {{names all} {waituntildone 1}} {
  variable SmbInfo  
  variable SmbPortId

  if {$names == "all"} {
    set names $SmbPortId
  } 

  foreach portname $names {
    set SmbInfo($portname-SmbSetTxMode) 1
  }

  SMB::SmbRun $names $waituntildone
}

proc ::SMB::SmbSetInterBurstGap {{name all} gap} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
	set name $SmbPortId
    }
    foreach portname $name {
	set SmbInfo($portname-SmbSetInterBurstGap) $gap
    }    
}

proc ::SMB::SmbSetMultiBurst {{name all} burst} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
	set name $SmbPortId
    }
    foreach portname $name {
	set SmbInfo($portname-SmbSetMultiBurst) $burst
    }    
}

proc ::SMB::SmbSetStandardMultiBurst {{name all} burst} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
	set name $SmbPortId
    }
    
    foreach portname $name {
      set burstsize [mb_burstSize 1000 $SmbInfo($portname-SmbSetFrameLength) 100]
      SMB::SmbSetInterBurstGap $name [mb_ibgSize 1000]
      SMB::SmbSetMultiBurst $name [expr int([bigcalc $burst/$burstsize])]
      SMB::SmbSetBurst $name $burstsize 
    }
}

proc ::SMB::SmbStop {{name all}} {
    variable SmbInfo
    variable SmbInfo_priv
    variable SmbPortId
    set streamlst {}
    global SBPort generatorList analyzerList CaptureAnalyzerFilterList rx_counters analyzerRunning

    if {$name == "all"} {
        htEcho 1 "\n(STC)Stopping Group."
        set genList {}
        set name $SmbPortId
        foreach {key value} [array get generatorList] {
            lappend genList $generatorList($key)
        }
        stc::perform generatorStop -generatorList $genList
        stc::perform GeneratorWaitForStop -generatorList $genList
        array set generatorList {}
        stc::perform analyzerStop -analyzerList $analyzerList
        unset analyzerRunning    
    } else {
        htEcho 1 "\n(STC)Stopping port $name"
        set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
        set generator1 [stc::get $portIndex -children-Generator]
        stc::perform generatorStop -generatorList $generator1
        stc::perform GeneratorWaitForStop -generatorList $generator1
    }
    after 2000
    if {!$SmbInfo_priv(global-SmbStreamEnabled)} {
        foreach port $name {
            set portIndex [lindex $SBPort($SmbInfo($port-DutPort)) 3]
            lappend streamlst [stc::get $portIndex -children-streamblock] 
        }
        stc::perform StreamBlockActivateCommand -StreamBlockList [join $streamlst] -Activate "FALSE"
    }
#    foreach portname $name {
#        set rx_handle [lindex $SBPort($SmbInfo($portname-DutPort)) 5]
#        set rx_counters($portname) [stc::get $rx_handle -resultHandleList]
#        if {[info exists CaptureAnalyzerFilterList($portname)]} {
#            foreach CaptureAnalyzerFilter1 $CaptureAnalyzerFilterList($portname) {
#                stc::delete $CaptureAnalyzerFilter1
#            }
#        }
#    }
    set resultReturn [stc::apply] 
}

proc ::SMB::SmbSetPhyMode {mode {port all}} {
    variable 10g_mode mode_port
    if {$mode == "wan"} {
        set 10g_mode "WAN"
    } else {
        set 10g_mode "LAN"
    }
    set mode_port $port
}

proc ::SMB::SmbSetSchedulingMode {name SchedulingMode} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set SmbInfo($portname-SmbSetSchedulingMode) $SchedulingMode
    }
}

proc ::SMB::SmbSetTxMode {name TxMode} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set SmbInfo($portname-SmbSetTxMode) $TxMode
    }
}

proc ::SMB::SmbSetFrameLength {name FrameLength} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set SmbInfo($portname-SmbSetFrameLength) $FrameLength
    }
}

proc ::SMB::SmbCreateDhcpv6Server {name {server all}} {
    variable SmbInfo
    variable SmbPortId
    global SBPort dhcpv6_server

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
    }
}

proc ::SMB::SmbDeleteDhcpv6Server {name {server all}} {
    variable SmbInfo
    variable SmbPortId
    global SBPort dhcpv6_server

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
    }
}

proc ::SMB::SmbStartDhcpv6Server {name {server all}} {
    variable SmbInfo
    variable SmbPortId
    global SBPort dhcpv6_server

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
    }
}

proc ::SMB::SmbStopDhcpv6Server {name {server all}} {
    variable SmbInfo
    variable SmbPortId
    global SBPort dhcpv6_server

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
    }
}

proc ::SMB::SmbGetDhcpv6ServerStats {name {server all}} {
    variable SmbInfo
    variable SmbPortId
    global SBPort dhcpv6_server

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set SmbCntCurrentBoundCount {CurrentBoundCount Number of sessions currently bound.}
        set SmbCntRxConfirmCount {RxConfirmCount Number of Confirm messages received.}
        set SmbCntRxDeclineCount {RxDeclineCount Number of Decline messages received.}
        set SmbCntRxInfoRequestCount {RxInfoRequestCount Number of Information-Request messages received.}
        set SmbCntRxRebindCount {RxRebindCount Number of Rebind messages received.}
        set SmbCntRxReleaseCount {RxReleaseCount Number of Release messages received.}
        set SmbCntRxRenewCount {RxRenewCount Number of Renew messages received.}
        set SmbCntRxRequestCount {RxRequestCount Number of Request messages received.}
        set SmbCntRxSolicitCount {RxSolicitCount Number of Solicit messages received.}
        set SmbCntTxAdvertiseCount {TxAdvertiseCount Number of Advertise messages transmitted.}
        set SmbCntTxReplyCount {TxReplyCount Number of Reply messages transmitted.}
        set SmbClientDuid {ClientDuid Client DUID value for this session.}
        set SmbClientIpv6Addr {ClientIpv6Addr Client IPv6 address for this session.}
        set SmbIaId {IaId An identifier for an IA.}
        set SmbLeaseLeft {LeaseLeft Lease time left.}
        set SmbLeaseTime {LeaseTime Lease time given to this session in seconds.}
        set SmbServerIndex {ServerIndex Server Index for this session.}
    }
}

proc ::SMB::SmbDeleteStream {names {stream all}} {
    variable SmbInfo
    variable SmbPortId
    global SBPort

    if {$names == "all"} {
        set names $SmbPortId
    }

    foreach name $names {
        set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
        if {[stc::get $portIndex -children-streamblock] != ""} {
            if {$stream == "all" } {
                htEcho 1 "(STC) Deleting all streams in $name"
                foreach streamBlock [stc::get $portIndex -children-streamblock] {
                    stc::delete $streamBlock
                }
            } elseif {$stream != "all"} {
                htEcho 1 "(STC) Deleting $stream stream(s) in $name"
                foreach streamBlock [lrange [stc::get $portIndex -children-streamblock] 0 [expr $stream - 1]] {
                    stc::delete $streamBlock
                }
            }
        }
    }
}

proc ::SMB::SmbDeleteStreamByIndex {name stream} {
    variable SmbInfo
    global SBPort
    set deleteList ""

    if {$name == "all"} {
        htEcho 1 "Error: all is not supported"
        return 0
    }
    htEcho 1 "(STC)Deleting specific($stream) stream(s) in $name"
    set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
    if {[stc::get $portIndex -children-streamblock] != ""} {
        #Get the list of all handles to be deleted
        foreach streamBlockIndex $stream {
            lappend deleteList [lindex [stc::get $portIndex -children-streamblock] $streamBlockIndex]
        }
        #Delete all streamBlocks in List
        foreach streamBlock $deleteList {
            stc::delete $streamBlock
        }
    }
}

proc ::SMB::SmbStartStreamByIndex {name stream} {
    variable SmbInfo
    global SBPort
    set startList ""

    if {$name == "all"} {
        htEcho 1 "Error: all is not supported"
        return 0
    }
    htEcho 1 "(STC)Starting traffic on specific($stream) stream(s) in $name"
    set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
    if {[stc::get $portIndex -children-streamblock] != ""} {
        #Get the list of all handles to be started
        foreach streamBlockIndex $stream {
            lappend startList [lindex [stc::get $portIndex -children-streamblock] $streamBlockIndex]
        }
        # Start traffic on streamBlocks in List
        stc::perform StreamBlockStartCommand -streamBlockList $startList
    }
}

proc ::SMB::SmbDeviceStart {name {index ""}} {
    variable SmbInfo
    global SBPort
    if {$index == ""} {
        stc::perform DevicesStartAllCommand
    } else {
        stc::perform DeviceStartCommand -DeviceList [lindex $SmbInfo($name-SmbEmulatedDevice) $index]
    }
}

proc ::SMB::SmbDeviceStop {name {index ""}} {
    variable SmbInfo
    global SBPort
    if {$index == ""} {
        stc::perform DevicesStopAllCommand
    } else {
        stc::perform DeviceStopCommand -DeviceList [lindex $SmbInfo($name-SmbEmulatedDevice) $index]
    }
}

proc ::SMB::SmbDeviceDelete {name} {
    variable SmbInfo
    global SBPort
    htEcho 1 "1st\n";
    set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
    if {[stc::get $portIndex -children-streamblock] != ""} {
        htEcho 1 "Inside loop - 2nd\n";
        htEcho 1 "(STC) Deleting all streams in $name"
        foreach streamBlock [stc::get $portIndex -children-EmulatedDevice] {
            stc::delete $streamBlock
        }
    }
    #set hnd [stc::get $SmbInfo($name-SmbEmulatedDevice) -children-Ipv4If]
    #stc::delete $hnd
    #stc::perform DeleteCommand -ConfigList $hnd
}

proc ::SMB::Smb1588ClockState {name {index 0}} {
    variable SmbInfo
    global SBPort
    set ptp_state [stc::get [lindex $SmbInfo($name-Smb1588ClockObj) $index] -ClockState ]
    puts "Clock-state : $ptp_state"
    return $ptp_state;
}

proc ::SMB::SmbStopStreamByIndex {name stream} {
    variable SmbInfo
    global SBPort
    set stopList ""

    if {$name == "all"} {
        htEcho 1 "Error: all is not supported"
        return 0
    }
    htEcho 1 "(STC)Stoping traffic on specific($stream) stream(s) in $name"
    set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
    if {[stc::get $portIndex -children-streamblock] != ""} {
        #Get the list of all handles to be stoped
        foreach streamBlockIndex $stream {
            lappend stopList [lindex [stc::get $portIndex -children-streamblock] $streamBlockIndex]
        }
        # Stop traffic on streamBlocks in List
        stc::perform StreamBlockStopCommand -streamBlockList $stopList
    }
}

proc ::SMB::SmbUpdateStreamblock {name stream params} {
    variable SmbInfo
    global SBPort
    set updateList ""

    set genConfigList       "DurationMode BurstSize Duration genLoadUnit FixedLoad InterFrameGap OversizeFrameThreshold SchedulingMode"
    set streamConfigList    "LoadUnit Load FrameLengthMode FixedFrameLength frameconfig InsertSig EnableFcsErrorInsertion FillType AllowInvalidHeaders Name MinFrameLength MaxFrameLength"
    set ethConfigList       "srcMac dstMac etherType preamble"
    set vlanConfigList      "cfi type id pri"

    if {$name == "all"} {
        htEcho 1 "Error: all is not supported"
    }
    htEcho 1 "(STC)Updating Streamblocks($stream) in $name"
    set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
    set generator1        [stc::get $portIndex -children-Generator]
    set generatorHandle   [stc::get $generator1 -children-GeneratorConfig]

    # GeneratorConfig related parameters
    foreach {key value} $params {
        if {[lsearch $genConfigList $key] != -1} {
            if {$key == "genLoadUnit"} {set key "LoadUnit"}
            stc::config $generatorHandle -$key $value
        }
    }

    if {[stc::get $portIndex -children-streamblock] != ""} {
        #Get the list of all handles to be updated
        foreach streamBlockIndex $stream {
            lappend updateList [lindex [stc::get $portIndex -children-streamblock] $streamBlockIndex]
        }
        foreach strmblk $updateList {
            set etherHandle        [stc::get $strmblk -children-ethernet:EthernetII]
            set vlanHandle         [stc::get $etherHandle -children-vlans]
            set outerVlanHandle    [lindex [stc::get $vlanHandle -children-vlan] 0]

            # StreamBlock related parameters
            foreach {key value} $params {
                if {[lsearch $streamConfigList $key] != -1} {
                    stc::config $strmblk -$key $value
                } elseif {[lsearch $ethConfigList $key] != -1} {
                    stc::config $etherHandle -$key $value
                } elseif {[lsearch $vlanConfigList $key] != -1} {
                    if {$key == "pri"} {set value [dec2bin $value]}
                    stc::config $outerVlanHandle -$key $value
                }
            }
            stc::perform StreamBlockUpdate -streamBlock $strmblk
        }
    }
}

proc ::SMB::SmbAddStream {names {streamName ""}} {
    variable SmbInfo
    variable SmbInfo_priv
    global SBPort

    foreach name $names {
        set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]

        if { $SmbInfo($name-SmbSetFrameRate) != 0 } {
            set loadMode1 "FRAMES_PER_SECOND"
            set load1 $SmbInfo($name-SmbSetFrameRate)
        } else {
            set loadMode1 "PERCENT_LINE_RATE"
            set load1 $SmbInfo($name-SmbSetUtil)
        }
        if {$streamName == ""} {
            set streamNum [llength [stc::get $portIndex -children-streamblock]]
            set streamName "StreamBlock $streamNum"
        }

        #**************** Multiburst config ***********************************
        if {$SmbInfo($name-SmbSetTxMode) == 2 || $SmbInfo($name-SmbSetTxMode) == 3} {
            set loadMode1 "INTER_BURST_GAP"
            set load1 [expr $SmbInfo($name-SmbSetInterBurstGap)/8]
        }

        #**************** Other stream configurations ************************
        if {$SmbInfo($name-SmbSetRandomBackground) == 0} {
            set filltype1 "CONSTANT"
        } else { set filltype1 "PRBS" }
        if {$SmbInfo($name-SmbSetRandomFrameSize) == 0} {
            set framemode1 "FIXED"
            set frameLength1 $SmbInfo($name-SmbSetFrameLength)
        } else {
            set framemode1 "RANDOM"
            set minFrameLength1 $SmbInfo($name-SmbSetMinRandomLength)
            set maxFrameLength1 $SmbInfo($name-SmbSetMaxRandomLength)
        }
        if {$SmbInfo($name-SmbSetCrc) == 0} {
            set crc_error1 "FALSE"
        } else { set crc_error1 "TRUE" }

        # Set the Stream block
        if { $framemode1 == "RANDOM" } {
            set streamBlock1 [stc::create StreamBlock -under $portIndex -EqualRxPortDistribution "FALSE" -LoadUnit $loadMode1 -Load $load1 -FrameLengthMode $framemode1 -frameconfig "" -InsertSig TRUE -EnableFcsErrorInsertion $crc_error1 -FillType $filltype1 -AllowInvalidHeaders "TRUE" -MaxFrameLength $maxFrameLength1 -MinFrameLength $minFrameLength1 -Name $streamName]
        } else {
            set streamBlock1 [stc::create StreamBlock -under $portIndex -EqualRxPortDistribution "FALSE" -LoadUnit $loadMode1 -Load $load1 -FrameLengthMode $framemode1 -FixedFrameLength $frameLength1 -frameconfig "" -InsertSig TRUE -EnableFcsErrorInsertion $crc_error1 -FillType $filltype1 -AllowInvalidHeaders "TRUE" -Name $streamName]
        }

        set dest_mac $SmbInfo($name-SmbSetDmac)
        set src_mac $SmbInfo($name-SmbSetSmac)
        set preamble1 $SmbInfo($name-SmbSetPreamble)

        #***************** Configure Background ***********************************    

        if {$SmbInfo($name-SmbSetBackground) != 0} {
            regexp ^(....)(.*) $SmbInfo($name-SmbSetBackground) match etype1 remFrame
            set hEthernet [stc::create ethernet:EthernetII -under $streamBlock1 -name sb1_eth -srcMac $src_mac -dstMac $dest_mac -etherType $etype1 -preamble $preamble1]
            if {$SmbInfo($name-SmbSetRandomFrameSize)} {
                set frmlen 1504
            } else {
                set frmlen $SmbInfo($name-SmbSetFrameLength)
            }
            set tempFrame [string range $remFrame 0 [expr [string length $remFrame] - 9]]
            set pattern $tempFrame

            if {$SmbInfo($name-SmbSetBackgroundRepeat)} {
                while {[string length $pattern] < [expr $frmlen*2]} {
                    append pattern $SmbInfo($name-SmbSetBackground)
                    if { [string length $pattern] > 4000 } { break }
                }
            }

            set Custom_1 [stc::create custom:Custom -under $streamBlock1 -Name "proto1" -pattern $pattern]

        } else {
            set hEthernet [stc::create ethernet:EthernetII -under $streamBlock1 -name sb1_eth -srcMac $src_mac -dstMac $dest_mac -preamble $preamble1]

            if {$SmbInfo($name-SmbSetVlan) != 0} {
                if {$SmbInfo($name-SmbSetVlan) > 4096} {
                    htEcho 1 "(SMB)Error:Illegal vlan (is $SmbInfo($name-SmbSetVlan))"
                    return
                }
                if {$SmbInfo($name-SmbSetVlanPrio) > 7} {
                    htEcho 1 "(SMB)Error:Illegal prio (is $SmbInfo($name-SmbSetVlanPrio))"
                    return
                }
                if {$SmbInfo($name-SmbSetVlanCfi) != 0 && $SmbInfo($name-SmbSetVlanCfi) != 1} {
                    htEcho 1 "(SMB)Error:Illegal CFI (is $SmbInfo($name-SmbSetVlanCfi))"
                    return
                }

                set vlan1ID $SmbInfo($name-SmbSetVlan)
                set vlan1Type $SmbInfo($name-SmbSetVlanTagId)
                set vlan1Prio [dec2bin $SmbInfo($name-SmbSetVlanPrio)]
                set vlan1Cfi $SmbInfo($name-SmbSetVlanCfi)

                set etherchild [stc::get $hEthernet -children]
                set hVlans [stc::create vlans -under $hEthernet]
                set hVlan1 [stc::create vlan -under $hVlans -cfi $vlan1Cfi -type $vlan1Type -id $vlan1ID -pri $vlan1Prio]

            }

            if {$SmbInfo($name-SmbSetVlan2) != 0} {
                if {$SmbInfo($name-SmbSetVlan2) > 4096} {
                    htEcho 1 "(SMB)Error:Illegal vlan (is $SmbInfo($name-SmbSetVlan))"
                    return
                }
                if {$SmbInfo($name-SmbSetVlanPrio2) > 7} {
                    htEcho 1 "(SMB)Error:Illegal prio (is $SmbInfo($name-SmbSetVlanPrio2))"
                    return
                }
                if {$SmbInfo($name-SmbSetVlanCfi2) != 0 && $SmbInfo($name-SmbSetVlanCfi2) != 1} {
                    htEcho 1 "(SMB)Error:Illegal CFI (is $SmbInfo($name-SmbSetVlanCfi2))"
                    return
                }

                set vlan2ID $SmbInfo($name-SmbSetVlan2)
                set vlan2Type $SmbInfo($name-SmbSetVlanTagId2)
                set vlan2Prio [dec2bin $SmbInfo($name-SmbSetVlanPrio2)]
                set vlan2Cfi $SmbInfo($name-SmbSetVlanCfi2)

                set etherchild [stc::get $hEthernet -children]
                set hVlan2 [stc::create vlan -under $hVlans -cfi $vlan2Cfi -type $vlan2Type -id $vlan2ID -pri $vlan2Prio]

            }

            if { $SmbInfo($name-SmbSetIPVer) == 4 } {
                set destIPAddr $SmbInfo($name-SmbSetDestIP)
                set destPreLen $SmbInfo($name-SmbSetDIPPrefixLen)
                set srcIPAddr $SmbInfo($name-SmbSetSrcIP)
                set srcPreLen $SmbInfo($name-SmbSetSIPPrefixLen)
                set IPTtl $SmbInfo($name-SmbSetIPHopLimit)
                set IPGateway $SmbInfo($name-SmbSetIPGateway)
                set IPDscp $SmbInfo($name-SmbSetIPDscp)
                set binIPDscp [dec2bin $IPDscp]
                if {[string length $binIPDscp] > 6} {
                    htEcho 1 "(SMB)Error:Illegal DSCP (is $SmbInfo($name-SmbSetIPDscp))"
                    return
                }
                while {[string length $binIPDscp] != 6} { set binIPDscp 0$binIPDscp}
                regexp ^(...)(...) $binIPDscp match bindscpHigh bindscpLow
                set DscpHigh [bin2dec $bindscpHigh]
                set DscpLow [bin2dec $bindscpLow]
                if {[string equal -nocase "tcp" $SmbInfo($name-SmbSetL4Prot)]} {
                    set protocol 6
                } elseif {[string equal -nocase "udp" $SmbInfo($name-SmbSetL4Prot)]} {
                    set protocol 17
                } else {
                    set protocol 253
                }
                set hIPv4 [stc::create ipv4:IPv4 -under $streamBlock1 -name sb1_ipv4 -destAddr $destIPAddr -destPrefixLength $destPreLen -gateway $IPGateway -prefixLength $srcPreLen -protocol $protocol -sourceAddr $srcIPAddr -ttl $IPTtl]
                set hTosDiffserv [stc::create tosDiffserv -under $hIPv4 -name my_tosdiffserv]
                set hDiffServ [stc::create diffServ -under $hTosDiffserv -name my_diffServ -dscpHigh $DscpHigh -dscpLow $DscpLow]

            } elseif { $SmbInfo($name-SmbSetIPVer) == 6 } {
                set destIPAddr $SmbInfo($name-SmbSetDestIP)
                set destPreLen $SmbInfo($name-SmbSetDIPPrefixLen)
                set srcIPAddr $SmbInfo($name-SmbSetSrcIP)
                set srcPreLen $SmbInfo($name-SmbSetSIPPrefixLen)
                set IPHopLimit $SmbInfo($name-SmbSetIPHopLimit)
                set IPGateway $SmbInfo($name-SmbSetIPGateway)
                set IPDscp [expr $SmbInfo($name-SmbSetIPDscp) << 2] ;# Left shift 2 bytes for getting "Traffic Class value"
                if {[string equal -nocase "tcp" $SmbInfo($name-SmbSetL4Prot)]} {
                    set protocol 6
                } elseif {[string equal -nocase "udp" $SmbInfo($name-SmbSetL4Prot)]} {
                    set protocol 17
                } else {
                    set protocol 59
                }
                set hIPv6 [stc::create ipv6:IPv6 -under $streamBlock1 -name sb1_ipv6 -destAddr $destIPAddr -destPrefixLength $destPreLen -gateway $IPGateway -prefixLength $srcPreLen -nextHeader $protocol -sourceAddr $srcIPAddr -hopLimit $IPHopLimit -trafficClass $IPDscp]
            }

            if {[string equal -nocase "tcp" $SmbInfo($name-SmbSetL4Prot)]} {
                set l4SrcPort $SmbInfo($name-SmbSetL4SrcPort)
                set l4DestPort $SmbInfo($name-SmbSetL4DestPort)
                set hTcp [stc::create tcp:Tcp -under $streamBlock1 -name sb1_tcp -destPort $l4DestPort -sourcePort $l4SrcPort]
            } elseif {[string equal -nocase "udp" $SmbInfo($name-SmbSetL4Prot)]} {
                set l4SrcPort $SmbInfo($name-SmbSetL4SrcPort)
                set l4DestPort $SmbInfo($name-SmbSetL4DestPort)
                set hUdp [stc::create udp:Udp -under $streamBlock1 -name sb1_udp -destPort $l4DestPort -sourcePort $l4SrcPort]
            }

        }

        set resultReturn [stc::apply]
        set SmbInfo_priv(global-SmbStreamEnabled) 1
        if ($SmbInfo($name-SmbApply)) {
            set SmbInfo($name-SmbApply) 0
            # Only apply not run frames
            return
        }
        incr SmbInfo($name-SmbStreamIndex)
    }

}

proc ::SMB::SmbRun {PortNameList {waituntildone 1}} {
    variable SmbInfo
    variable SmbInfo_priv
    variable 10g_mode
    variable mode_port
    global SBPort generatorList 10G_Port CaptureAnalyzerFilterList 

    set CaptureAnalyzerFilterList ""
    set genList {}

    if {$10G_Port} {
        if {$mode_port == "all"} {
            foreach name $PortNameList {
                set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
                set etherHandle1 [stc::get $portIndex -activephy-Targets]
                stc::config $etherHandle1 -PortMode $10g_mode
            }
        } else {
            set portIndex [lindex $SBPort($SmbInfo($mode_port-DutPort)) 3]
            set etherHandle1 [stc::get $portIndex -activephy-Targets]
            stc::config $etherHandle1 -PortMode $10g_mode
        }
        set resultReturn [stc::apply]
    }
    foreach name $PortNameList {
        set generatorList(-$name) ""
        set SmbInfo($name-SmbSetTxActive) 1
        set portIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]

        if { $SmbInfo($name-SmbSetFrameRate) != 0 } {
            set loadMode1 "FRAMES_PER_SECOND"
            set load1 $SmbInfo($name-SmbSetFrameRate)
        } else {
            set loadMode1 "PERCENT_LINE_RATE"
            set load1 $SmbInfo($name-SmbSetUtil)
        }
        set duration 1
        set burstSize 1
        set interFrameGap [expr $SmbInfo($name-SmbSetIfg)/8]
        set oversize 10240

        if {!$SmbInfo($name-SmbSetTxActive)} { continue }
        #**************** Main config ***********************************
#    set BasicGigTx(ulGap) $SmbInfo($name-SmbSetIfg) 
        if {$SmbInfo($name-SmbSetTxMode) == 0} {
            set TxMode "CONTINUOUS"

            #**************** Singleburst config *********************************
        } elseif {$SmbInfo($name-SmbSetTxMode) == 1} {
            set TxMode "BURSTS"
            set burstSize $SmbInfo($name-SmbSetBurst)

            #**************** Multiburst config ***********************************
        } elseif {$SmbInfo($name-SmbSetTxMode) == 2} {
            set TxMode "BURSTS"
            set burstSize $SmbInfo($name-SmbSetBurst)
            set duration $SmbInfo($name-SmbSetMultiBurst)
            set loadMode1 "INTER_BURST_GAP"
            set load1 [expr $SmbInfo($name-SmbSetInterBurstGap)/8]

            #**************** Multiburst continuous config ************************
        } else { 
            set TxMode "CONTINUOUS" 
            set burstSize $SmbInfo($name-SmbSetBurst)
            set duration $SmbInfo($name-SmbSetMultiBurst)
            set loadMode1 "INTER_BURST_GAP"
            set load1 [expr $SmbInfo($name-SmbSetInterBurstGap)/8]
        }

        #**************** Scheduling Mode configurations ************************
        if {$SmbInfo($name-SmbSetSchedulingMode) == 0} {
            set schedulingMode "PORT_BASED"
        } elseif {$SmbInfo($name-SmbSetSchedulingMode) == 1} { 
            set schedulingMode "RATE_BASED" 
        } elseif {$SmbInfo($name-SmbSetSchedulingMode) == 2} { 
            set schedulingMode "PRIORITY_BASED" 
        }

        #**************** Other stream configurations ************************
        if {$SmbInfo($name-SmbSetRandomBackground) == 0} {
            set filltype1 "CONSTANT"
        } else { set filltype1 "PRBS" }
        if {$SmbInfo($name-SmbSetRandomFrameSize) == 0} {
            set framemode1 "FIXED"
            set frameLength1 $SmbInfo($name-SmbSetFrameLength)
        } else {
            set framemode1 "RANDOM"
            set minFrameLength1 $SmbInfo($name-SmbSetMinRandomLength)
            set maxFrameLength1 $SmbInfo($name-SmbSetMaxRandomLength)
        }
        if {$SmbInfo($name-SmbSetCrc) == 0} {
            set crc_error1 "FALSE"
        } else { set crc_error1 "TRUE" }

        if {!$SmbInfo_priv(global-SmbStreamEnabled)} {   ;# Check if StreamBlocks are not created yet
            # Set the Stream block
            if { $framemode1 == "RANDOM" } {
                set streamBlock1 [stc::create StreamBlock -under $portIndex -EqualRxPortDistribution "FALSE" -LoadUnit $loadMode1 -Load $load1 -FrameLengthMode $framemode1 -frameconfig "" -InsertSig FALSE -EnableFcsErrorInsertion $crc_error1 -FillType $filltype1 -AllowInvalidHeaders "TRUE" -MaxFrameLength $maxFrameLength1 -MinFrameLength $minFrameLength1 ]
            } else {
                set streamBlock1 [stc::create StreamBlock -under $portIndex -EqualRxPortDistribution "FALSE" -LoadUnit $loadMode1 -Load $load1 -FrameLengthMode $framemode1 -FixedFrameLength $frameLength1 -frameconfig "" -InsertSig FALSE -EnableFcsErrorInsertion $crc_error1 -FillType $filltype1 -AllowInvalidHeaders "TRUE"]
            }

            set dest_mac $SmbInfo($name-SmbSetDmac)
            set src_mac $SmbInfo($name-SmbSetSmac)
            set preamble1 $SmbInfo($name-SmbSetPreamble)

            #***************** Configure Background ***********************************    

            if {$SmbInfo($name-SmbSetBackground) != 0} {
                regexp ^(....)(.*) $SmbInfo($name-SmbSetBackground) match etype1 remFrame
                set hEthernet [stc::create ethernet:EthernetII -under $streamBlock1 -name sb1_eth -srcMac $src_mac -dstMac $dest_mac -etherType $etype1 -preamble $preamble1]
                if {$SmbInfo($name-SmbSetRandomFrameSize)} {
                    set frmlen 1504
                } else {
                    set frmlen $SmbInfo($name-SmbSetFrameLength)
                }
                set tempFrame [string range $remFrame 0 [expr [string length $remFrame] - 9]]
                set pattern $tempFrame

                if {$SmbInfo($name-SmbSetBackgroundRepeat)} {
                    while {[string length $pattern] < [expr $frmlen*2]} {
                        append pattern $SmbInfo($name-SmbSetBackground)
                        if { [string length $pattern] > 4000 } { break }
                    }
                }

                set Custom_1 [stc::create custom:Custom -under $streamBlock1 -Name "proto1" -pattern $pattern]

            } else {
                set hEthernet [stc::create ethernet:EthernetII -under $streamBlock1 -name sb1_eth -srcMac $src_mac -dstMac $dest_mac -preamble $preamble1]

                if {$SmbInfo($name-SmbSetVlan) != 0} {
                    if {$SmbInfo($name-SmbSetVlan) > 4096} {
                        htEcho 1 "(SMB)Error:Illegal vlan (is $SmbInfo($name-SmbSetVlan))"
                        return
                    }
                    if {$SmbInfo($name-SmbSetVlanPrio) > 7} {
                        htEcho 1 "(SMB)Error:Illegal prio (is $SmbInfo($name-SmbSetVlanPrio))"
                        return
                    }
                    if {$SmbInfo($name-SmbSetVlanCfi) != 0 && $SmbInfo($name-SmbSetVlanCfi) != 1} {
                        htEcho 1 "(SMB)Error:Illegal CFI (is $SmbInfo($name-SmbSetVlanCfi))"
                        return
                    }

                    set vlan1ID $SmbInfo($name-SmbSetVlan)
                    set vlan1Type $SmbInfo($name-SmbSetVlanTagId)
                    set vlan1Prio [dec2bin $SmbInfo($name-SmbSetVlanPrio)]
                    set vlan1Cfi $SmbInfo($name-SmbSetVlanCfi)

                    set etherchild [stc::get $hEthernet -children]
                    set hVlans [stc::create vlans -under $hEthernet]
                    set hVlan1 [stc::create vlan -under $hVlans -cfi $vlan1Cfi -type $vlan1Type -id $vlan1ID -pri $vlan1Prio]

                }

                if {$SmbInfo($name-SmbSetVlan2) != 0} {
                    if {$SmbInfo($name-SmbSetVlan2) > 4096} {
                        htEcho 1 "(SMB)Error:Illegal vlan (is $SmbInfo($name-SmbSetVlan))"
                        return
                    }
                    if {$SmbInfo($name-SmbSetVlanPrio2) > 7} {
                        htEcho 1 "(SMB)Error:Illegal prio (is $SmbInfo($name-SmbSetVlanPrio2))"
                        return
                    }
                    if {$SmbInfo($name-SmbSetVlanCfi2) != 0 && $SmbInfo($name-SmbSetVlanCfi2) != 1} {
                        htEcho 1 "(SMB)Error:Illegal CFI (is $SmbInfo($name-SmbSetVlanCfi2))"
                        return
                    }

                    set vlan2ID $SmbInfo($name-SmbSetVlan2)
                    set vlan2Type $SmbInfo($name-SmbSetVlanTagId2)
                    set vlan2Prio [dec2bin $SmbInfo($name-SmbSetVlanPrio2)]
                    set vlan2Cfi $SmbInfo($name-SmbSetVlanCfi2)

                    set etherchild [stc::get $hEthernet -children]
                    set hVlan2 [stc::create vlan -under $hVlans -cfi $vlan2Cfi -type $vlan2Type -id $vlan2ID -pri $vlan2Prio]

                }

                if { $SmbInfo($name-SmbSetIPVer) == 4 } {
                    set destIPAddr $SmbInfo($name-SmbSetDestIP)
                    set destPreLen $SmbInfo($name-SmbSetDIPPrefixLen)
                    set srcIPAddr $SmbInfo($name-SmbSetSrcIP)
                    set srcPreLen $SmbInfo($name-SmbSetSIPPrefixLen)
                    set IPTtl $SmbInfo($name-SmbSetIPHopLimit)
                    set IPGateway $SmbInfo($name-SmbSetIPGateway)
                    set IPDscp $SmbInfo($name-SmbSetIPDscp)
                    set binIPDscp [dec2bin $IPDscp]
                    if {[string length $binIPDscp] > 6} {
                        htEcho 1 "(SMB)Error:Illegal DSCP (is $SmbInfo($name-SmbSetIPDscp))"
                        return
                    }
                    while {[string length $binIPDscp] != 6} { set binIPDscp 0$binIPDscp}
                    regexp ^(...)(...) $binIPDscp match bindscpHigh bindscpLow
                    set DscpHigh [bin2dec $bindscpHigh]
                    set DscpLow [bin2dec $bindscpLow]
                    if {[string equal -nocase "tcp" $SmbInfo($name-SmbSetL4Prot)]} {
                        set protocol 6
                    } elseif {[string equal -nocase "udp" $SmbInfo($name-SmbSetL4Prot)]} {
                        set protocol 17
                    } else {
                        set protocol 253
                    }
                    set hIPv4 [stc::create ipv4:IPv4 -under $streamBlock1 -name sb1_ipv4 -destAddr $destIPAddr -destPrefixLength $destPreLen -gateway $IPGateway -prefixLength $srcPreLen -protocol $protocol -sourceAddr $srcIPAddr -ttl $IPTtl]
                    set hTosDiffserv [stc::create tosDiffserv -under $hIPv4 -name my_tosdiffserv]
                    set hDiffServ [stc::create diffServ -under $hTosDiffserv -name my_diffServ -dscpHigh $DscpHigh -dscpLow $DscpLow]

                } elseif { $SmbInfo($name-SmbSetIPVer) == 6 } {
                    set destIPAddr $SmbInfo($name-SmbSetDestIP)
                    set destPreLen $SmbInfo($name-SmbSetDIPPrefixLen)
                    set srcIPAddr $SmbInfo($name-SmbSetSrcIP)
                    set srcPreLen $SmbInfo($name-SmbSetSIPPrefixLen)
                    set IPHopLimit $SmbInfo($name-SmbSetIPHopLimit)
                    set IPGateway $SmbInfo($name-SmbSetIPGateway)
                    set IPDscp $SmbInfo($name-SmbSetIPDscp)
                    if {[string equal -nocase "tcp" $SmbInfo($name-SmbSetL4Prot)]} {
                        set protocol 6
                    } elseif {[string equal -nocase "udp" $SmbInfo($name-SmbSetL4Prot)]} {
                        set protocol 17
                    } else {
                        set protocol 59
                    }
                    set hIPv6 [stc::create ipv6:IPv6 -under $streamBlock1 -name sb1_ipv6 -destAddr $destIPAddr -destPrefixLength $destPreLen -gateway $IPGateway -prefixLength $srcPreLen -nextHeader $protocol -sourceAddr $srcIPAddr -hopLimit $IPHopLimit -trafficClass $IPDscp]
                }

                if {[string equal -nocase "tcp" $SmbInfo($name-SmbSetL4Prot)]} {
                    set l4SrcPort $SmbInfo($name-SmbSetL4SrcPort)
                    set l4DestPort $SmbInfo($name-SmbSetL4DestPort)
                    set hTcp [stc::create tcp:Tcp -under $streamBlock1 -name sb1_tcp -destPort $l4DestPort -sourcePort $l4SrcPort]
                } elseif {[string equal -nocase "udp" $SmbInfo($name-SmbSetL4Prot)]} {
                    set l4SrcPort $SmbInfo($name-SmbSetL4SrcPort)
                    set l4DestPort $SmbInfo($name-SmbSetL4DestPort)
                    set hUdp [stc::create udp:Udp -under $streamBlock1 -name sb1_udp -destPort $l4DestPort -sourcePort $l4SrcPort]
                }

            }

            #**************** VFD1 setup = DMAC************************************
            if {$SmbInfo($name-SmbSetDmacMode) == "incr"} {
                set vfd1Mode "INCR"
            } elseif {$SmbInfo($name-SmbSetDmacMode) == "decr"} {
                set vfd1Mode "DECR"
            } elseif {$SmbInfo($name-SmbSetDmacMode) == "random"} {
                set vfd1Mode "SHUFFLE"
            } else {
                set vfd1Mode ""
            }
            set vfd1count $SmbInfo($name-SmbSetDmacCycleCount)
            set vfd1data [BuildMac5 $SmbInfo($name-SmbSetDmac)]

            if {$vfd1Mode != ""} {
                set RangeModifier(1) [stc::create "RangeModifier" -under $streamBlock1 -Mask {FFFFFFFF} -StepValue {00000001} -RecycleCount $vfd1count -Offset 2 -ModifierMode $vfd1Mode -DataType "BYTE" -Data $vfd1data -OffsetReference {sb1_eth.dstMac} -Name {vfd1} ]
            }

            #**************** VFD2 setup = SMAC************************************
            if {$SmbInfo($name-SmbSetSmacMode) == "incr"} {
                set vfd2Mode "INCR"
            } elseif {$SmbInfo($name-SmbSetSmacMode) == "decr"} {
                set vfd2Mode "DECR"
            } elseif {$SmbInfo($name-SmbSetSmacMode) == "random"} {
                set vfd2Mode "SHUFFLE"
            } else {
                set vfd2Mode ""
            }
            set vfd2count $SmbInfo($name-SmbSetSmacCycleCount)
            set vfd2data [BuildMac5 $SmbInfo($name-SmbSetSmac)]

            if {$vfd2Mode != ""} {
                set RangeModifier(2) [stc::create "RangeModifier" -under $streamBlock1 -Mask {FFFFFFFF} -StepValue {00000001} -RecycleCount $vfd2count -Offset 2 -ModifierMode $vfd2Mode -DataType "BYTE" -Data $vfd2data -OffsetReference {sb1_eth.srcMac} -Name {vfd2} ]
            }

            set resultReturn [stc::apply]

        }

        #***************** Generator Settings *****************************************
        set generator1 [stc::get $portIndex -children-Generator]
        set generatorList(-$name) $generator1
        stc::config $generator1 -Name "Generator 1"
        set generatorConfig1 [stc::get $generator1 -children-GeneratorConfig]
        stc::config $generatorConfig1  -DurationMode $TxMode -BurstSize $burstSize -Duration $duration -LoadUnit $loadMode1 -FixedLoad $load1 -InterFrameGap $interFrameGap -OversizeFrameThreshold $oversize -SchedulingMode $schedulingMode

        #***************** Trigger pattern *********************************************
        set hCapture [lindex $SBPort($SmbInfo($name-DutPort)) 6]
        set CaptureFilter [stc::get $hCapture -children-CaptureFilter]
        set CaptureAnalyzerFilter1 [stc::create "CaptureAnalyzerFilter" -under $CaptureFilter -IsSelected "TRUE" -FilterDescription {Trigger1} -Offset $SmbInfo($name-SmbSetTriggerOffset) -Value $SmbInfo($name-SmbSetTrigger) -Mask "255 255 255 255 255 255" -FrameConfig {<frame><config><pdus></pdus></config></frame>} ]
#    if {[info exists CaptureAnalyzerFilterList]} {
            lappend CaptureAnalyzerFilterList $CaptureAnalyzerFilter1
#    } else {
#        set CaptureAnalyzerFilterList "$CaptureAnalyzerFilter1"
#    }

        if ($SmbInfo($name-SmbApply)) {
            set SmbInfo($name-SmbApply) 0
            # Only apply not run frames
            return
        }
        # Add to Tx group
        lappend txports [SmbPort $SmbInfo($name-DutPort)]
    }

    if {![info exist txports]} { 
        htEcho 1 "(STC)No Ports have any frames configured!  You have to configure how many frames you want to send."
        return
    }

# Configure the analyzer ports and apply all configs
    if {![info exists analyzerCfg]} {
        ConfigAnalyzer SBPort
    }

    if {[info exists CaptureAnalyzerFilterList]} {
        foreach CaptureAnalyzerFilter1 $CaptureAnalyzerFilterList {
            stc::delete $CaptureAnalyzerFilter1
        }
    }
    set resultReturn [stc::apply]
#**************** Start port group **************************************
    htEcho 1 "(STC)Transmitting on stcports \[[lsort $txports]\]..." -nonewline; flush stdout
#  HGClearPort
    after 2000
# Press start
    if {![info exists analyzerRunning]} {
        StartAnalyzer SBPort
    }

    foreach name $PortNameList {
        lappend genList $generatorList(-$name)
    }
    # start all generators
    stc::perform generatorStart -generatorList $genList

# The script will wait until there is no activity on the TX counters

    if { $waituntildone } {
        WaitUntilSmbDone $PortNameList
    } else {
        htEcho 1 ""
    } 
}

proc SMBEnableHistogram {{name all}} {

}

proc SMB_update_stream_counters {portname port stream total} {
    variable SmbInfo_priv
    foreach sector $SmbInfo_priv($portname-SmbRxStreamsData_clear) {
        foreach record $sector {
            if {([lindex $record 0] == $port) && ([lindex $record 1] == $stream)} {
                set total [expr $total - [lindex $record 2]]
            }
        }
    }
    return $total
}

proc ::SMB::SmbGetStreamCounters {{PortNameList all} {counter all}} {
    variable SmbInfo
    variable SmbInfo_priv
    variable SmbPortId
    global SBPort DutPorts dutPortNames

    if {$PortNameList == "all"} {
        set PortNameList $SmbPortId
    }

    foreach portname $PortNameList {
        set SmbInfo_priv($portname-SmbTxStreamsData) ""
        set SmbInfo_priv($portname-SmbRxStreamsData) ""
        set SmbInfo_priv($portname-SmbRxStreamIndex) 0
    }

    foreach portname $PortNameList {
        set portIndex [lindex $SBPort($SmbInfo($portname-DutPort)) 3]
        set tx_resultDataSet_$portname [stc::subscribe -Parent [lindex [stc::get system1 -children-Project] 0] -RecordsPerPage 256 -ResultParent $portIndex -ConfigType "StreamBlock" -resulttype TxStreamBlockResults]
        set rx_resultDataSet_$portname [stc::subscribe -Parent [lindex [stc::get system1 -children-Project] 0] -RecordsPerPage 256 -ResultParent $portIndex -ConfigType "StreamBlock" -resulttype rxstreamsummaryresults -filterList "[lindex [stc::get system1.Project(1) -children-RxPortResultFilter] 0]" -interval 1]

        stc::perform RefreshResultViewCommand -ResultDataSet [set tx_resultDataSet_$portname]
        stc::perform RefreshResultViewCommand -ResultDataSet [set rx_resultDataSet_$portname]
        after 3000
        set tx_results_$portname [stc::get [set tx_resultDataSet_$portname] -resultHandleList]
        set rx_results_$portname [stc::get [set rx_resultDataSet_$portname] -resultHandleList]

        foreach tx_results1 [set tx_results_$portname] rx_results2 [set rx_results_$portname] {
            array set tx_counts [stc::get $tx_results1]
            foreach rx_results1 [stc::get $rx_results2 -resultchild-Targets] {
                array set rx_counts [stc::get $rx_results1]
                set rx_port_index [stc::get [stc::get $rx_results1 -parent] -parent]
                set result [regexp {[0-9]} $rx_port_index match]
                set dutPortIndex [lindex $DutPorts [expr $match - 1]]
                if {[info exists dutPortNames($dutPortIndex)]} {
                    set rx_port $dutPortNames($dutPortIndex)
                } else {
                     htEcho 1 "Warning: Either Broadcast, Mutlicast frames recieved or Flooded frames recieved on unexpected port $dutPortIndex"
                     continue
                }
                set streamNum $rx_counts(-Comp32)
                set cntRxStreamFrames $rx_counts(-FrameCount)
                set minmLatency $rx_counts(-MinLatency)
                set maxmLatency $rx_counts(-MaxLatency)
                set avrgLatency $rx_counts(-AvgLatency)
                set rxFrameRate $rx_counts(-FrameRate)
                set rxBitRate $rx_counts(-BitRate)

                lappend SmbInfo_priv($rx_port-SmbRxStreamsData) [list $portname $streamNum $cntRxStreamFrames $minmLatency $maxmLatency $avrgLatency $rxFrameRate $rxBitRate]

            }
            set cntTxStreamFrames $tx_counts(-FrameCount)
            set txFrameRate $tx_counts(-FrameRate)
            set txStreamName $tx_counts(-parent)
            set txBitRate $tx_counts(-BitRate)

            if {[info exists streamNum]} {
                lappend SmbInfo_priv($portname-SmbTxStreamsData) $streamNum $cntTxStreamFrames $txFrameRate $txStreamName $txBitRate
                unset streamNum
            } else {
                htEcho 1 "No Rx StreamBlock found for $tx_counts(-parent)"
            }
        }
    }
}

proc ::SMB::SmbGetStreamNext {{name all}} {
    variable SmbInfo
    variable SmbInfo_priv
    variable SmbPortId

    if {$name == "all"} {
        set name $SmbPortId
    }
    set data_exist 0

    foreach portname $name {
        set stream_indx $SmbInfo_priv($portname-SmbRxStreamIndex)
        set stream [lindex $SmbInfo_priv($portname-SmbRxStreamsData) $stream_indx]

        if {$stream == ""} {
            set stream {0 0 0 0 0 0 0}
        } else {
            set data_exist 1
        }
        set SmbInfo($portname-SmbCntRxStreamTxPort) [lindex $stream 0]
        set SmbInfo($portname-SmbCntRxStreamId) [lindex $stream 1]
        set SmbInfo($portname-SmbCntRxStreamFrames) [lindex $stream 2]
        set SmbInfo($portname-SmbCntRxStreamMinLatency) [lindex $stream 3]
        set SmbInfo($portname-SmbCntRxStreamMaxLatency) [lindex $stream 4]
        set SmbInfo($portname-SmbCntRxStreamAvgLatency) [lindex $stream 5]
        set SmbInfo($portname-SmbRxStreamFrameRate) [lindex $stream 6]
        set SmbInfo($portname-SmbRxStreamBitRate) [lindex $stream 7] ;# Rx Stream Rate in bps
        incr SmbInfo_priv($portname-SmbRxStreamIndex)
    }

    return $data_exist
}

proc ::SMB::SmbSetBackground {{name all} pattern} {
    variable SmbInfo
    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set SmbInfo($portname-SmbSetBackground) $pattern
    }

}

proc ::SMB::SmbGetCounters {{name all} {counter all}} {
    variable SmbInfo
    variable SmbInfo_priv
    variable SmbPortId
    global SBPort rx_counters

    if $SmbInfo_priv(global-SmbStreamEnabled) {
        SMB::SmbGetStreamCounters $name $counter
    }

    if {$name == "all"} {
        set name $SmbPortId
    }


    foreach portname $name {
        set tx_handle [lindex $SBPort($SmbInfo($portname-DutPort)) 4]
        set rx_handle [lindex $SBPort($SmbInfo($portname-DutPort)) 5]

        # Get the RX and TX statistics from STC
        set tx_counter [stc::get $tx_handle -resultHandleList]
        if {[info exists rx_counters($portname)] && $rx_counters($portname) != ""} {
            set rx_counter $rx_counters($portname)
        } else {
            set rx_counter [stc::get $rx_handle -resultHandleList]
        }

        array set rx_results [stc::get $rx_counter]
        array set tx_results [stc::get $tx_counter]
        set SmbInfo($portname-SmbCntTxFrames) $tx_results(-TotalFrameCount)
        set SmbInfo($portname-SmbCntTxPktRate) $tx_results(-TotalFrameRate)
        set SmbInfo($portname-SmbCntRxFrames) $rx_results(-TotalFrameCount)
        set SmbInfo($portname-SmbCntRxCollision) 0
        set SmbInfo($portname-SmbCntRxTrigger) $rx_results(-ComboTriggerCount)
        set SmbInfo($portname-SmbCntRxBytes) $rx_results(-TotalOctetCount)
        set SmbInfo($portname-SmbCntRxCRC) $rx_results(-FcsErrorFrameCount)
        set SmbInfo($portname-SmbCntRxOversize) $rx_results(-OversizeFrameCount)
        set SmbInfo($portname-SmbCntRxUndersize) $rx_results(-UndersizeFrameCount)
        set SmbInfo($portname-SmbCntRxPktRate) $rx_results(-TotalFrameRate)
        set SmbInfo($portname-SmbCntTxBytes) $tx_results(-TotalOctetCount)
        set SmbInfo($portname-SmbCntRxBytesRate) $rx_results(-TotalOctetRate)
        set SmbInfo($portname-SmbCntTxGenBitRate) $tx_results(-GeneratorBitRate)

    }
#    foreach CaptureAnalyzerFilter1 $CaptureAnalyzerFilterList {
#        stc::delete $CaptureAnalyzerFilter1
#    }
    set resultReturn [stc::apply]

    if {$counter != "all"} {
        return $SmbInfo($portname-$counter)
    }
}

#Start frame capture on the STC ports
proc ::SMB::SmbStartCapture {{name all}} {
    variable SmbInfo
    variable SmbPortId
    global SBPort 
 
    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set portIndex [lindex $SBPort($SmbInfo($portname-DutPort)) 3]
        set hCapture [lindex $SBPort($SmbInfo($portname-DutPort)) 6]
#        if {$SmbInfo($portname-SmbCapturePreamble) != 0} {
        stc::config $hCapture -mode REGULAR_MODE -srcMode TX_RX_MODE
#        } else {
#            set premLength [expr [string length $SmbInfo($portname-SmbSetPreamble)]/2]
#            stc::config $hCapture -mode REGULAR_MODE -srcMode TX_RX_MODE -SliceMode "ENABLE" -SliceOffset $premLength -SliceCaptureSize 4000
#        }
        stc::apply
        stc::perform CaptureStart -captureProxyId $hCapture
    }

}

#Get the captured frames
proc ::SMB::SmbGetCapturedFrames {{name all} {no_of_frames 100}} {
    variable SmbInfo
    variable SmbPortId
    global  SBPort ht

    if {$name == "all"} {
        set name $SmbPortId
    }

    foreach portname $name {
        set hCapture [lindex $SBPort($SmbInfo($portname-DutPort)) 6]
        stc::perform CaptureStop -captureProxyId $hCapture
        set frameCount [stc::get $hCapture -PktCount]
        puts -nonewline "\nSBPort Captured $frameCount frames. Logging: "

        for {set i 0} {$i < $frameCount} {incr i} {

            if  {$i >= $no_of_frames} {
                break;
            }

            array set frameInfo [stc::perform CaptureGetFrameCommand -CaptureProxyId $hCapture -FrameIndex $i]
            set capframe $frameInfo(-PacketData)
            if {$SmbInfo($portname-SmbCapturePreamble) == 0} {
                set my_patt .
                for {set j 1} {$j < [string length $SmbInfo($portname-SmbSetPreamble)]} {incr j} {
                    append my_patt "."
                }
                regexp ^[set my_patt](.*) $capframe match9 rest_frame
                set capframe $rest_frame
            }
            set captureframe($SmbInfo($portname-DutPort),$i) $capframe
            lappend SmbInfo($portname-SmbCapture) $capframe

            set timestamp $frameInfo(-Timestamp)
            lappend SmbInfo($portname-SmbCaptureTimeStamp) $timestamp

            set capFrameLength $$frameInfo(-DataLength)
            lappend SmbInfo($portname-SmbCaptureFrameLength) $capFrameLength

            unset capframe
            array unset frameInfo
        }
        unset frameCount
    }

}

# Clear capture lists on the STC ports
proc ::SMB::SmbClearCaptureData {{name all}} {
    variable SmbInfo
    variable SmbPortId

    if {$name == "all"} {
        set name $SmbPortId
    }
    foreach portname $name {
        set SmbInfo($portname-SmbCapture) {}
        set SmbInfo($portname-SmbCaptureTimeStamp) {}
		set SmbInfo($portname-SmbCaptureFrameLength) {}
    }
}

proc ::SMB::ArrayGetCounter {name counter} {
    variable SmbInfo 
    return $SmbInfo($name-$counter)
}

proc ::SMB::ArraySetCounter {name counter {value 0}} {
  variable SmbInfo 
  set SmbInfo($name-$counter) $value
}

proc ::SMB::SmbSetRandomBackground {name bck} {
    variable SmbInfo 
    foreach portname $name {
      set SmbInfo($portname-SmbSetRandomBackground) $bck
    }

}

proc WaitUntilSmbDone { PortNameList } {
    variable SmbInfo
    variable SmbInfo_priv
    global SBPort ht CaptureAnalyzerFilterList rx_counters
    set streamlst {}
    set teststart [exec date +%s]
    foreach portname $PortNameList {
        set portIndex [lindex $SBPort($SmbInfo($portname-DutPort)) 3]
        set generator1 [stc::get $portIndex -children-Generator]
        stc::perform GeneratorWaitForStop -generatorList $generator1
        lappend streamlst [stc::get $portIndex -children-streamblock]
    }
    if {!$SmbInfo_priv(global-SmbStreamEnabled)} {
        stc::perform StreamBlockActivateCommand -StreamBlockList [join $streamlst] -Activate "FALSE"
    }
    set teststop [exec date +%s]
    htEcho $ht(chatty) "([expr $teststop-$teststart-1] sec)"
#    foreach portname $PortNameList {
#      set rx_handle [lindex $SBPort($SmbInfo($portname-DutPort)) 5]
#      set rx_counters($portname) [stc::get $rx_handle -resultHandleList]
#      if {[info exists CaptureAnalyzerFilterList($portname)]} {
#        foreach CaptureAnalyzerFilter1 $CaptureAnalyzerFilterList($portname) {
#          stc::delete $CaptureAnalyzerFilter1
#        }
#      }
#    }
    set resultReturn [stc::apply]
}


### Primarily this proc will add device and later support for other protocols like OSPF, RIP, etc will be added
proc ::SMB::SmbAddDevice {names} {
    variable SmbInfo
    global SBPort
    global hProject
    foreach name $names {
        set prtIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3]
        ### Creating Emulated Device
        set emulatedDev [stc::create "EmulatedDevice" -under $hProject -DeviceCount $SmbInfo($name-SmbDeviceCount) -EnablePingResponse "TRUE"];
        lappend SmbInfo($name-SmbEmulatedDevice) $emulatedDev;

        ### Creating Interface Layer IPv4
        if {4 == $SmbInfo($name-SmbSetIPVer)} {
            set hIpv4If [stc::create "Ipv4If" -under $emulatedDev -Address $SmbInfo($name-SmbDeviceIPAddress) -AddrStep $SmbInfo($name-SmbDeviceAddrStep) -PrefixLength $SmbInfo($name-SmbDevicePrefixLen) -Gateway $SmbInfo($name-SmbDeviceGateway) -GatewayMac $SmbInfo($name-SmbDeviceGatewayMac) -GatewayStep $SmbInfo($name-SmbDeviceGatewayStep)];
        }
        ### Creating Interface Layer IPv6
        if {6 == $SmbInfo($name-SmbSetIPVer)} {
            set hIpv6If [stc::create "Ipv6If" -under $emulatedDev -Address $SmbInfo($name-SmbDeviceIPv6Address) -AddrStep $SmbInfo($name-SmbDeviceIPv6AddrStep) -PrefixLength $SmbInfo($name-SmbDevicePrefixLen) -Gateway $SmbInfo($name-SmbDeviceIPv6Gateway) -GatewayMac $SmbInfo($name-SmbDeviceGatewayMac) -GatewayStep $SmbInfo($name-SmbDeviceIPv6GatewayStep)];
        }

        ### Creating Ethernet II Layer
        set hEthIIIf [stc::create "EthIIIf" -under $emulatedDev -SourceMac $SmbInfo($name-SmbDeviceSrcMac) -SrcMacStep $SmbInfo($name-SmbDeviceSrcMacStep)];
        ### Creating VLAN Layer
        set hVlanIf [stc::create "VlanIf" -under $emulatedDev -VlanId $SmbInfo($name-SmbDeviceVlan) -IdStep $SmbInfo($name-SmbDeviceVlanIDStep) -Priority $SmbInfo($name-SmbDeviceVlanPrio)]
        ### Creating 1588
        if {1 == $SmbInfo($name-SmbSet1588Clock)} {
            set ptpIf [stc::create "Ieee1588v2ClockConfig" -under $emulatedDev -Encap $SmbInfo($name-SmbEncap) -DelayMechanism $SmbInfo($name-SmbDelayMechanism) -StepMode $SmbInfo($name-SmbStepMode) -MessagingMode $SmbInfo($name-SmbMessagingMode) -LogSyncInterval $SmbInfo($name-SmbLogSyncInterval) -LogAnnounceInterval $SmbInfo($name-SmbLogAnnounceInterval) -LogMinDelayRequestInterval $SmbInfo($name-SmbLogMinDelayRequestInterval) -ClockIdentity $SmbInfo($name-SmbClockIdentity) -ClockClass $SmbInfo($name-SmbClockClass) -ClockAccuracy $SmbInfo($name-SmbClockAccuracy) -Priority1 $SmbInfo($name-SmbPriority1) -Priority2 $SmbInfo($name-SmbPriority2)]
            lappend SmbInfo($name-Smb1588ClockObj) $ptpIf;
        }
        ### Set up relationships
        stc::config $prtIndex -AffiliationPort-sources $SmbInfo($name-SmbEmulatedDevice);
        if {4 == $SmbInfo($name-SmbSetIPVer)} {
            stc::config $emulatedDev -TopLevelIf-targets $hIpv4If;
            stc::config $emulatedDev -PrimaryIf-targets $hIpv4If;
            stc::config $hIpv4If -StackedOnEndpoint-targets $hVlanIf;
        }
        if {6 == $SmbInfo($name-SmbSetIPVer)} {
            stc::config $emulatedDev -TopLevelIf-targets $hIpv6If;
            stc::config $emulatedDev -PrimaryIf-targets $hIpv6If;
            stc::config $hIpv6If -StackedOnEndpoint-targets $hVlanIf;
        }
        if {1 == $SmbInfo($name-SmbSet1588Clock)} {
            stc::config $ptpIf -UsesIf-targets $hEthIIIf;
        }
        stc::config $hVlanIf -StackedOnEndpoint-targets $hEthIIIf;
        set resultReturn [stc::apply];
    }
}


proc ::SMB::SmbPingDevice {names ipVer dstAddr {devIndex all}} {
    variable SmbInfo;
    global SBPort;

    foreach name $names {
        set prtIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3];
        if {[regexp -nocase "all" $devIndex]} { set devList $SmbInfo($name-SmbEmulatedDevice);
        } else { set devList [lindex $SmbInfo($name-SmbEmulatedDevice) [expr $devIndex - 1]]; }

        foreach devId $devList {
            if {[regexp -nocase $ipVer "IPv4"]} {
                stc::perform PingStartCommand -DeviceList $devId -PingIpv4DstAddr $dstAddr -FrameCount $SmbInfo($name-SmbDevicePingPkts) -WaitForPingToFinish "TRUE";
            } elseif {[regexp -nocase $ipVer "IPv6"]} {
                stc::perform PingStartCommand -DeviceList $devId -PingIpv6DstAddr $dstAddr -FrameCount $SmbInfo($name-SmbDevicePingPkts) -WaitForPingToFinish "TRUE";
            } else { htEcho 1 "\nError: Invalid IP Version"; }
            set pingRes [stc::get [stc::get $prtIndex -Children-PingReport] -PingResult];
            set successPingCnt [stc::get [stc::get $prtIndex -Children-PingReport] -SuccessfulPingCount];
            htEcho 1 "$pingRes";
            if {!$successPingCnt} { htEcho 1 "Error: Ping is failed\n";
            } elseif {$SmbInfo($name-SmbDevicePingPkts) == $successPingCnt} { htEcho 1 "Ping is successful\n";
            } else { htEcho 1 "Error: Mismatch in Ping packet counts\n"; }
        }
    }
}


proc ::SMB::SmbStartArpDevice {names {devIndex all}} {
    variable SmbInfo;
    global SBPort;
    foreach name $names {
        set prtIndex [lindex $SBPort($SmbInfo($name-DutPort)) 3];
        if {[regexp -nocase "all" $devIndex]} { set devList $SmbInfo($name-SmbEmulatedDevice);
        } else { set devList [lindex $SmbInfo($name-SmbEmulatedDevice) [expr $devIndex - 1]]; }

        foreach devId $devList {
            htEcho 1 "\nEmulated Device is $devId";
            set arpPerf [stc::perform ArpNdStartCommand -HandleList $devId -WaitForArpToFinish "TRUE"];
            set arpResult [stc::get $prtIndex -Children-ArpNdReport];
            set SmbInfo($name-DeviceArpNdStatus) [stc::get $arpResult -ArpNdStatus];
            switch -nocase $SmbInfo($name-DeviceArpNdStatus) {
                "SUCCESSFUL"    { htEcho 1 "\nAttempted ARP under Port_$prtIndex Device_$devId is successful"; }
                "FAILURE"       { htEcho 1 "\nError: Attempted ARP under Port_$prtIndex Device_$devId is failed"; }
                "IDLE"          { htEcho 1 "\nError: Attempted ARP under Port_$prtIndex Device_$devId is not in progress" }
                "INPROGRESS"    { htEcho 1 "\nError: Attempted ARP under Port_$prtIndex Device_$devId is still in progress" }
            }
        }
        ### To get the Resolved Gateway MAC Address
        stc::perform ArpNdUpdateArpCache -HandleList $devId;
        set hArpCacheRes [stc::get $prtIndex -Children-ArpCache];
        set hArpCacheData [stc::get $hArpCacheRes -ArpCacheData];
        set SmbInfo($name-SmbArpResMacAddr) "";
        regexp -nocase {Device\s+\d+\s+\S+\s+\S+\s+(\S+)} [string trim $hArpCacheData "{}"] - SmbInfo($name-SmbArpResMacAddr);
    }
}


}; #End NameSpace


proc mb_burstSize {PortSpeed frmSize ppm} {
  if {$frmSize == "rnd"} {
    set frmSize [expr (1518-64)/2]
  }
  set preamble 8
  set ifg 96
  
  set nomFps [expr ($PortSpeed * 1000000.0)/(8*$frmSize+96+64)]
  set ppm_diff [expr $nomFps / 1000000.0 * $ppm]
  set desFps [expr $nomFps - $ppm_diff]
  
  set clockRate_bps [expr 1000000 * $PortSpeed]
  set clockRate_ns [expr 1000000000 / $clockRate_bps]
  set clockRes [expr 16.0/1000000000]
  set bitsPerFrame [expr ($frmSize + $preamble) * 8 + $ifg]
  set nomFps_bps [expr $nomFps * $bitsPerFrame]
  set nomDes_bps [expr $desFps * $bitsPerFrame]
  set bitsToSkip [format %f [expr $nomFps_bps - $nomDes_bps]]
  set timeToSkip [expr $bitsToSkip / $nomFps_bps]
  set ticksToInsert [expr $timeToSkip / $clockRes]
  
  set IBG [expr $clockRate_ns * 96 + ($clockRes*1000000000)]
  set Burst [expr $nomFps / $ticksToInsert]

  return [expr int($Burst)]
}


proc mb_ibgSize { PortSpeed } {

  if {$PortSpeed == 1000} {
    set clockRes [expr 16.0/1000000000]
  } elseif {$PortSpeed == 100} {
    set clockRes [expr 40.0/1000000000]
  } elseif {$PortSpeed == 10} {
    set clockRes [expr 400.0/1000000000]
  }
  
  set clockRate_bps [expr 1000000 * $PortSpeed]
  set clockRate_ns [expr 1000000000 / $clockRate_bps]
  
  set IBG [expr $clockRate_ns * 96 + ($clockRes*1000000000)]
  
  return [expr int($IBG)]
}

proc d_smb {args} {
  global DutPorts SBPort stcipaddress SMB_copper 
  set cmd_name "d_smb"

  set hlpTxt \
      "Usage:$cmd_name \[-h\] \[\[<param>:<value>\]\]\
      \n  Miscellaneous functions not covered by other d_xxx functions. \
      \n\
      \n-h:    Print this help text.\
      \n\
      \nOptional arguments:\
      \n<mask>/<m>  Port mask/range, '0-7' (default)\
      \n\
      \n<spd>/<s>   Port speed, '10', '100', '1000' (default).\
      \n\
      \n<dplx>/<d>  Duplex mode, 'hdx', 'fdx' (default).\
      \n\
      \n s  Duplex mode, 'hdx', 'fdx' (default).\
      \n\
      \n\
      \n<fc>/<f>    Flow control, 0/1 (disabled) (default).\
      \n\
      \n<master_slave>|<ms> force master=master / force slave=slave / no force=auto (default auto).\
      \n\
      \n<aneg>/<an> Autonegotiation 0/1 (default 1).\
      \n\
      \n<an_10HD> 10HD aneg supported 0/1 (default controlled by spd/dplx).\
      \n<an_10FD> 10FD aneg supported 0/1 (default controlled by spd/dplx).\
      \n<an_100FD> 100FD aneg supported 0/1 (default controlled by spd/dplx).\
      \n<an_100FD> 100FD aneg supported 0/1 (default controlled by spd/dplx).\
      \n<an_1000FD> 1000FD aneg supported 0/1 (default controlled by spd/dplx).\
      \n<an_1000FD> 1000FD aneg supported 0/1 (default controlled by spd/dplx).\
      \n\
      \n<status> Returns speed/duplex of the phy i.e. 1000FDX | 1000HDX | 100FDX | 100HDX | 10FDX | 10HDX.\
      \n\
      \nExample:\
      \nd_smb mask:0-7 s:1000 d:fdx
      \n"
  # If argument==-h, show help
  if {[lindex $args 0] == "-h"} {
    dCmdHelp $hlpTxt
    return
  }

  if {![info exists stcipaddress]} {
    return
  }

  # Default values
  set mask $DutPorts
  set speed 0
  set duplex "FULL"
  set fc "FALSE"
  set aneg 1
  set ms 0
  set an_10HD 0
  set an_10FD 0
  set an_100HD 0
  set an_100FD 0
  set an_1000HD 0
  set an_1000FD 0
  set register0 4928
  set an_register 1
  set register9 0

  foreach arg $args {
    regexp {([A-Za-z0-9_-]+):([a-z0-9,-_ ]*)} $arg match cmd value
    if {$cmd == "spd" || $cmd == "speed" || $cmd == "s"} {
      set speed $value
    } elseif {$cmd == "dplx" || $cmd == "d"} {
      if { $value == "hdx" } {
        set duplex "HALF"
      }
    } elseif {$cmd == "mask" || $cmd == "m"} {
      set mask [get_range $value]
    } elseif {$cmd == "fc" || $cmd == "f"} {
      if { $value == 1} {
        set fc "TRUE"
      }
    } elseif {$cmd == "master_slave" || $cmd == "ms"} {
      if {$value == "master"} {
	set ms 2
      } elseif {$value == "slave"} {
	set ms 1
      }
    } elseif {$cmd == "aneg" || $cmd == "an"} {
      if {$value == 0} {
        set aneg 0
      }
    } elseif {$cmd == "an_10HD" || $cmd == "10HD"} {
      set an_10HD $value
    } elseif {$cmd == "an_10FD" || $cmd == "10FD"} {
      set an_10FD $value
    } elseif {$cmd == "an_100HD" || $cmd == "100HD"} {
      set an_100HD $value
    } elseif {$cmd == "an_100FD" || $cmd == "100FD"} {
      set an_100FD $value
    } elseif {$cmd == "an_1000HD" || $cmd == "1000HD"} {
      set an_1000HD $value
    } elseif {$cmd == "an_1000FD" || $cmd == "1000FD"} {
      set an_1000FD $value
    } elseif {$cmd == "status"} {
      set portIndex [lindex $SBPort($mask) 3]
      if {$SMB_copper} {
        set etherHandle1 [stc::get $portIndex -activephy-Targets]
      } else {
        htEcho 1 "(STC)The speed status for fiber port cannot be found"
        return 0
      }
      set linkStatus [stc::get $etherHandle1 -LinkStatus]
      if {$linkStatus != "UP"} {
	# autoneg complete is not set
	return 0
      } else {
        set linkSpeed [stc::get $etherHandle1 -LineSpeedStatus]
        set linkDuplex [stc::get $etherHandle1 -DuplexStatus]
	if {$linkSpeed == "SPEED_1G" && $linkDuplex == "FULL" } {
	  return "1000FDX"	  
	} elseif {$linkSpeed == "SPEED_100M" && $linkDuplex == "FULL" } {
	  return "100FDX"	  
	} elseif {$linkSpeed == "SPEED_100M" && $linkDuplex == "HALF" } {
	  return "100HDX"	  
	} elseif {$linkSpeed == "SPEED_10M" && $linkDuplex == "FULL" } {
	  return "10FDX"	  
	} elseif {$linkSpeed == "SPEED_10M" && $linkDuplex == "HALF" } {
	  return "10HDX"	  		
	} else {
	  htEcho 1 "(STC)Do not know speed/duplex status:$speed_status"
	  return 0
	}
      }
      
    } else {
      htEcho 1 "(STC)Dunno parameter:$arg"
    }
  }

  # 'd_smb' will default to advertise all speeds
  if {$aneg} {
    if {![regexp speed: $args] &&  ![regexp s: $args] &&  ![regexp spd: $args]} {
      if { $an_10HD != 1 && $an_10FD != 1 && $an_100HD != 1 && $an_100FD != 1 && $an_1000FD != 1 } {
        set an_10HD 1
        set an_10FD 1
        set an_100HD 1
        set an_100FD 1
        set an_1000FD 1    
      }
    }
  }

  if {$speed > 0} {   
    if {$duplex == "FULL"} {
      if {$speed == 1000} {
        set portSpeed "SPEED_1G"
        set an_1000FD 1
      } elseif {$speed == 100} {
        set portSpeed "SPEED_100M"
	set an_100FD 1
      } elseif {$speed == 10} {
        set portSpeed "SPEED_10M"
	set an_10FD 1
      }
    } elseif {$duplex == "HALF"} {
      if {$speed == 100} {
        set portSpeed "SPEED_100M"
	set an_100HD 1
      } elseif {$speed == 10} {
        set portSpeed "SPEED_10M"
	set an_10HD 1
      }
    }
  }
  if {$speed == "10g" || $speed == "10G"} {
    # Do nothing - YET
    htEcho 1 "(STC)STC:Port:\[StcPorts $mask\] - Running STC 10G in default mode"
    return
  }

#Set the different register values
  if {$an_100FD} {
    set an_register [expr $an_register + 256]
  }
  if {$an_100HD} {
    set an_register [expr $an_register + 128]
  }
  if {$an_10FD} {
    set an_register [expr $an_register + 64]
  }
  if {$an_10HD} {
    set an_register [expr $an_register + 32]
  }

  if {$an_1000FD} {
    set register9 [expr $register9 + 512]
  }
  if {$ms != 0} {
    set register9 [expr $register9 + 4096]
  }
  if {$ms == 2} {
    set register9 [expr $register9 + 2048]
  }
  
  set mask [get_range $mask]

  foreach port $mask {
    set portIndex [lindex $SBPort($port) 3]
    set etherHandle1 [stc::get $portIndex -activephy-Targets]

#   htEcho 1 "-------aneg=$aneg, register0=$register0, an_register=$an_register, register9=$register9, duplex=$duplex, portSpeed=$portSpeed----------"

    if {$aneg} { ;# If autoneg on
      htEcho 1 "(STC)STC:Configuring Aneg cap. on stcport:[SmbPort $port] to 1GFD:$an_1000FD 100FD:$an_100FD 100HD:$an_100HD 10FD:$an_10FD 10HD:$an_10HD, FC:$fc M/S:$ms"

      # If autoneg is on set the registers
      stc::config $etherHandle1 -PortSetupMode "REGISTERS_ONLY" -flowcontrol $fc
      set MII [stc::get $etherHandle1 -children-MII]
      set MIIregister [stc::get $MII -children]
      stc::config [lindex $MIIregister 0] -Address 0 -RegValue $register0  ; #enable autoneg and restart autoneg
      stc::config [lindex $MIIregister 4] -Address 4 -RegValue $an_register ; #Set the autoneg advertising speed and duplex
      stc::config [lindex $MIIregister 9] -Address 9 -RegValue $register9
      stc::perform PortSetupRestartAutoNegotiationCommand -portList $portIndex
      
     
    } else { ;# Autoneg is off
      stc::config $etherHandle1 -PortSetupMode "PORTCONFIG_ONLY" -flowcontrol $fc -AutoNegotiation "FALSE" -Duplex $duplex -LineSpeed $portSpeed

    }
  }

  set resultReturn [stc::apply]
}


proc WaitForSmbLink {dutports {waitmax 30}} {
  set aneg_notdone 1
  set anegstart [exec date +%s]
  while {$aneg_notdone} {
    set aneg_notdone 0
    after 1000	    
    foreach p $dutports {
      if {[d_smb m:$p status:] == 0} { set aneg_notdone 1 }
    }	    
    if {[expr [exec date +%s]-$anegstart] > $waitmax} {
      return -1
    }
  }
  return [expr [exec date +%s]-$anegstart]
}

proc SmbPort {port} {
  global DutPorts StcPorts
  return [lindex $StcPorts [lsearch $DutPorts $port]]
}

proc bigcalc {args} {
  # Unix calc prg
  return [exec echo $args | bc -l]
}
