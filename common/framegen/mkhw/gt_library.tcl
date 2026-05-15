#########################################-*- mode: tcl; tcl-indent-level: 2 -*-
#                              Copyright Notice:                              #
#                                                                             #
#  This document contains confidential and proprietary information.           #
#  Reproduction or usage of this document, in part or whole, by any means,    #
#  electrical, mechanical, optical, chemical or otherwise is prohibited,      #
#  without written permission from Vitesse Simiconductor.                     #
#                                                                             #
#  The information contained herein is protected by Danish and international  #
#  copyright laws.                                                            #
###############################################################################
# $Log: gt_library.tcl,v $
# Revision 1.28  2004/09/30 12:37:58  ljt
# Correction for port setup done
#
# Revision 1.27  2004/09/28 11:52:10  ljt
# Corrected some 48-port issues when running on 24-port
#
# Revision 1.26  2004/08/19 10:03:17  ljt
# preparing code to run on 48-port Jetway
#
# Revision 1.25  2004/08/18 13:22:44  ljt
# Added misc debug functions
#
# Revision 1.24  2004/08/18 13:15:31  bjo
# port numbers are not necesarry anymore
#
# Revision 1.23  2004/08/18 12:04:21  bjo
# moved and changed ParcePstFiles to support one file name
#
# Revision 1.22  2004/08/16 14:55:07  ljt
# Added link status update after changing port settings
#
# Revision 1.21  2004/08/16 11:35:08  ljt
# Corrected infinite loop in gt_update_info function
#
# Revision 1.20  2004/07/14 08:54:24  bjo
# forced XtraMode to 1
#
# Revision 1.19  2004/07/14 07:57:34  bjo
# gave magicnumber a value
#
# Revision 1.18  2004/06/29 15:09:32  ljt
# Moved all tcl setup functions to C
#
# Revision 1.17  2004/06/18 14:32:34  ljt
# Changed port numbering to 1..26
#
# Revision 1.16  2004/06/17 08:15:47  ljt
# Added trigger info
#
# Revision 1.15  2004/06/17 08:02:44  ljt
# Removed link debug info
#
# Revision 1.14  2004/06/17 07:55:08  bjo
# made cnt_string global
#
# Revision 1.13  2004/06/17 07:14:53  ljt
# Removed package Thread
#
# Revision 1.12  2004/06/16 15:22:01  ljt
# Corrected Link status
#
# Revision 1.11  2004/06/16 15:02:48  bjo
# removed a bug
#
# Revision 1.0  2004/06/16 10:35:43  ljt
# Updated gt_update_info and removed some after commands
#
# Revision 1.9  2004/06/16 08:45:30  bjo
# modified the gt_shaper proc
#
# Revision 1.8  2004/06/15 08:57:57  ljt
# Added gt_update_info
#
# Revision 1.7  2004/06/15 06:33:18  bjo
# modified the pst parser proc
#
# Revision 1.6  2004/06/14 15:10:11  ljt
# Corrected help text and gt_show_all_counters
#
# Revision 1.5  2004/06/14 15:05:27  ljt
# Added gt_clear_counters
#
# Revision 1.4  2004/06/14 11:13:49  bjo
# Using hardcoded register values for getting L3 counters
#
# Revision 1.3  2004/06/11 09:29:58  ljt
# Removed gt_show_all counters. Modified gt_show_counters to display counters from a port mask.
#
# Revision 1.2  2004/06/10 08:51:58  bjo
# Change the syntax of the CLI commands to 'gt_xxx'
#
# Revision 1.1  2004/06/10 08:29:26  bjo
# Gatwick Tester Library added to CVS
#                                                        #
###############################################################################


set chip_port_map(0) -1
set chip_port_map(1) 8
set chip_port_map(2) 9
set chip_port_map(3) 10
set chip_port_map(4) 11
set chip_port_map(5) 15
set chip_port_map(6) 14
set chip_port_map(7) 13
set chip_port_map(8) 12
set chip_port_map(9) 16
set chip_port_map(10) 17
set chip_port_map(11) 18
set chip_port_map(12) 19
set chip_port_map(13) 23
set chip_port_map(14) 22
set chip_port_map(15) 21
set chip_port_map(16) 20
set chip_port_map(17) 24
set chip_port_map(18) 25
set chip_port_map(19) 26
set chip_port_map(20) 27
set chip_port_map(21) 31
set chip_port_map(22) 30
set chip_port_map(23) 29
set chip_port_map(24) 28
set chip_port_map(25) 0
set chip_port_map(26) 4

set portSpeed(0) 0
for {set port 1} {$port < 25} {incr port} {
  set portSpeed($port) 1000
}
set portSpeed(25) 10G
set portSpeed(26) 10G

# Verbosity level unless already known (default: quiet)
if {[llength [array names ht quiet]] == 0} {
    set ht(quiet)          0
    set ht(chatty)         1
    set ht(debug)          0
}

# Procedure for conditioned echo (depending on verbosity level)
proc htEcho {lvl args} {
    global ht UserTimeUnit

    if {$lvl} {
#	echo "[exb_now] $UserTimeUnit: [join $args]"
	puts "[join $args]"
    }
}
# htEcho


# Variables settings
global gtSock
if {![info exist gtSock]} {
  set gtSock -1
}


proc gt_help {} {

  puts "Usage: gt_reset"
  puts "Resets and defaults the switch to gatwick tester\n"

  puts "Usage: gt_cpu_run <menu item at the gt_program>"
  puts "Executes the program at the genie board\n"

  puts "Usage: gt_stimulator_port_mode <speed> <dutports> <duplex> <flowcontrol>"
  puts "Configures the chip (tester) and phy's to the given value and restarts aneg\n"

  puts "Usage: gt_read_counter <port> <counter>"
  puts "Gets the counter wanted. 'all' will dump them all.\n"

  puts "Usage: gt_add_trigger <port> <dmac(xx-xx-xx-xx-xx-xx)>"
  puts "Sets up a DMAC trigger (L3 router leg)\n"

  puts "Usage: gt_read_trigger <port>"
  puts "Get the no. of triggered frames.\n"

  puts "Usage: gt_del_trigger <port>"
  puts "Remove the trigger\n"

  puts "Usage: gt_shaper_setup <port> <rate in %>. (or '200ppm' to avoid clock difference)"
  puts "Set up the shaper with given rate\n"

  puts "Usage: gt_load_pst <port>  (or 'all' to load all found PST files)"
  puts "Load the frames from the PST files\n"

  puts "Usage: gt_connect <ip>)"
  puts "Connects to genie board for fast_service usage\n"

  puts "Usage: gt_init <portMask>"
  puts "Resets ports and sets them up to 'gt' mode\n"

  puts "Usage: gt_loadframe <port> <frameList>\n"
  puts "Loads frames to port. Format: {<frame1> <frame2> ..}\n"

  puts "Usage: gt_start <portMask> <count>"
  puts "Start the gt replay and transmits approx <count> frames\n"

  puts "Usage: gt_stop <portMask>"
  puts "Stops the gt replay\n"


  puts "Usage: gt_show_counters <portMask>"
  puts "Displays all counters for a port(s)\n"

  puts "Usage: gt_clear_counters"
  puts "Clear all counters for port(s)\n"
}


proc gt_reset {args} {
  if {$args == "-h"} {
    puts "Syntax: gt_init"
    puts "Resets and defaults the switch to gatwick tester"
    return
  }

  # Reset_soft
  puts -nonewline "Resetting chip.."
  gw_wr cpu_cca soft_reset_ctrl 0x80000001
  puts "Done"

  if {[regexp "all" $args]} {
    reset_soft
    # Setting Phy's"
    phy_config
  }

  # Initialize MAC table
  #  gw_mac_init
  gw_wr -u an_l2_ps l2_mac_ctrl mac_table_cmd 5

  # Initialize port map table
  #  gw_pmap_init
  gw_wr -u an_rl_l3 rl_port_map_ctrl port_table_cmd 1

  # Initialize IRLID table
  #  gw_irlid_init
  gw_wr -u an_rl_l3 rl_ctrl rl_cmd 1

  # Initialize Router Leg Table
  gw_wr -u an_rl_l3 rl_ctrl rl_cmd 1

  # Enable and initialize source,aggregation and PGID tables
  gw_wr -s an_l2_ps ps_cfg src_mask_ena 1
  gw_wr -s an_l2_ps ps_cfg aggr_ena 1
  gw_wr -u an_l2_ps ps_cfg pgid_ena 1

  #  gw_src_init
  gw_wr -u an_l2_ps ps_src_ctrl src_table_cmd 1

  #  gw_aggr_init
  gw_wr -u an_l2_ps ps_aggr_ctrl aggr_table_cmd 1

  #  gw_pgid_init
  gw_wr -u an_l2_ps ps_pgid_ctrl pgid_table_cmd 1

  # Set the arbiter to frame-oriented mode
  gw_wr ar cong_mode_cfg 0


  # Enable Rx queue system
  puts -nonewline "Enable Rx queue system..."
  foreach device {0x28 0x2c 0x30 0x34 0x38 0x3c} {
    foreach q {0x08 0x28 0x48 0x68} {
      gw_wr -wr $device $q 0xff
    }
  }
  puts "Done"

  # Enable Tx queue system
  puts -nonewline "Enable Tx queue system..."
  foreach device {0x29 0x2D 0x31 0x35 0x39 0x3d} {
    foreach q {0x00 0x20 0x40 0x60} {
      gw_wr -wr $device $q 0xff
    }
  }
  puts "Done"

  # Enable MAC's:
  puts -nonewline "Setting IFG, reset_ctrl and mode_cfg..."
  foreach mac_device {0x2A 0x2E 0x32 0x36 0x3A 0x3E } {
    foreach port_ifg {0x05 0x15 0x25 0x35} {
      gw_wr -wr $mac_device $port_ifg 0x715
    }
    foreach port_reset_ctrl {0x08 0x18 0x28 0x38} {
      gw_wr -wr $mac_device $port_reset_ctrl 0x8
    }
    foreach port_mode_cfg {0x00 0x10 0x20 0x30} {
      gw_wr -wr $mac_device $port_mode_cfg 0x5B
    }
  }
  puts "Done"
  if {![regexp "switch" $args]} {
    # Make the Arbiter discard all frames (not forward them)
    gw_wr ar dest_disable_cfg 0x5555
  } else {
    puts "Obs. The tester is working as a switch."
  }
}


proc GTLoadPstFrames { {chkports all} } {
  global ht
  set totalCfgTx 0
  if { [regexp {src} [exec pwd] match] } {
    set srcdir [exec pwd]
    regexp {(/src.+)$} $srcdir match tcdir
    regexp {^(.+)src(.+)$} [exec pwd] match a b
    set objdir [append a obj $b]
    cd $objdir
  }
  puts [pwd]

  set PstStatusOk [ParcePstFiles PortFrameArray TxPortlist XtraMode]


  if {![info exist TxPortlist]} {
    puts "(fg)Did not find any pst files or they where empty. Hint: Do a 'make clean' and try again."
    ExitNow
  }


  foreach TxPort $TxPortlist {
    set SMB_signature 0
    set SMB_trigger 0
    set SMB_rndifg 0
    set SMB_rndseed 0
    set SMB_rndfrmsz 0
    set SMB_multiburst 0
    set SMB_framerate 0
    set fillbckground 1
    set syncvector 0
    set frameIndex 1
    set frameCount 0
    set waitnow 0
    set magicvalue 106

    regexp {0*([0-9]+)} $TxPort match txPort

    if { [info exist numFrames($TxPort)] } {unset numFrames($TxPort)}
    set streamIndex 1

    while { [info exist PortFrameArray($TxPort,$frameIndex)]} {
      if { [info exist PortFrameArray($TxPort,$frameIndex,F)] && !$XtraMode } {
	set orgFrame $PortFrameArray($TxPort,$frameIndex,F)
	# Stamp frame
	set frmlen [expr [string length $PortFrameArray($TxPort,$frameIndex,F)] / 2]
	if {$frmlen < 128} {
	  # undersize frame
	  set magicindex [expr $frmlen - 4 - 18]
	} else {
	  set magicindex 106
	}
	set txFrame [StampFrame $PortFrameArray($TxPort,$frameIndex,F) $TxPort $frameIndex $magicvalue $magicindex]
      } elseif { [info exist PortFrameArray($TxPort,$frameIndex,F)] && $XtraMode} {
	set orgFrame $PortFrameArray($TxPort,$frameIndex,F)
	# Xtra mode (no stamping)
	set txFrame $PortFrameArray($TxPort,$frameIndex,F)
      } elseif { [info exist PortFrameArray($TxPort,$frameIndex,R)] && $XtraMode} {
	set orgFrame $PortFrameArray($TxPort,$frameIndex,R)
	# Raw frame (no stamping)
	set txFrame $PortFrameArray($TxPort,$frameIndex,R)
      } else {
	# this is a set or wait
      }
      if { !$frameIndex == 0 } {
	#	ConvertToSBports $SBPort($TxPort) hub card port

	if {$fillbckground} {
	  #FillFrameBackground $orgFrame $hub $card $port
	  set fillbckground 0
	}

	# The global SMB parameters can be in any stream, need to remember which
	if {[info exist PortFrameArray($TxPort,$frameIndex,signature)]} {
	  set SMB_signature 1
	  set HistogramActive 1
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,trigger1)]} {
	  set SMB_trigger $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,randomifg)]} {
	  set SMB_rndifg $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,randomseed)]} {
	  set SMB_rndseed $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,randomframesize)]} {
	  set SMB_rndfrmsz $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,multiburst)]} {
	  set SMB_multiburst $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,framerate)] || [info exist PortFrameArray($TxPort,$frameIndex,load)]} {
	  set SMB_framerate $frameIndex
	}

	## Load stream to Smartbits card ##
	## When using 1 stream per port and the payload is random then traditional mode is used to enable fully random payload
	## after the mac addresses.  Smartmetrics mode only supports random payload after 64 or 128 bytes.

	#	LoadStream $TxPort $txFrame $frameIndex PortFrameArray $hub $card $port
	puts "Loading txFrame:$txFrame"
	lappend txFrames $txFrame
	incr streamIndex
	incr frameCount
      }

      if { [info exist PortFrameArray($TxPort,$frameIndex,Sync)]} {
	if {[info exist syncPorts]} {
	  if {[lsearch $syncPorts $TxPort] < 0} { lappend syncPorts $TxPort }
	} else {
	  lappend syncPorts $TxPort
	}
	foreach synclist $PortFrameArray($TxPort,$frameIndex,Sync) {
	  lappend syncvectorlist($TxPort) $synclist
	  set waitnow 1
	}
	#puts "($TxPort):$syncvectorlist($TxPort)"
      }
      # Get the framecount for this port
      if { [info exist PortFrameArray($TxPort,$frameIndex,singleburst)] } {
	set numFrames($TxPort) $PortFrameArray($TxPort,$frameIndex,singleburst)
      }

      incr frameIndex
      if { $waitnow} {
	set frameIndexWaitPorts($TxPort) $frameIndex
	set waitnow 0
	break
      }
    }
    # end while. No more frames (streams) for this port

    #    GTLoadFrames $TxPort $TxFrames
    set TxFrames {}

    #########################   Check for Global smartbits parameters  ######################
    if { ![info exist numFrames($TxPort)] } {
      set numFrames($TxPort) $frameCount
    }
    set frameCount 0
    #    struct_new TxStr NSPortTransmit
    if {[info exist PortFrameArray($TxPort,[expr $frameIndex-1],G)]} {
      set TxStr(ulInterFrameGap) $PortFrameArray($TxPort,[expr $frameIndex-1],G)
    }
    # Check for trigger 1
    if {$SMB_trigger} {
      set triglength [expr [string length $PortFrameArray($TxPort,$SMB_trigger,trigger1)] / 2]
      set trigpattern $PortFrameArray($TxPort,$SMB_trigger,trigger1)
      set trigStr(Offset) [expr $PortFrameArray($TxPort,$SMB_trigger,trig1Offset) * 8]
      set trigStr(Range) $triglength

      puts "Setting Trigger:Length:$triglength Setting Trigger:$trigpattern"


      gt_add_trigger $txPort $trigpattern

    }
    # Check for random IFG
    if {$SMB_rndifg} {
      set TxStr(ucRandomGapEnable) 1
      set TxStr(ulMinRandomGap) $PortFrameArray($TxPort,$SMB_rndifg,MinRandomIfg)
      set TxStr(ulMaxRandomGap) $PortFrameArray($TxPort,$SMB_rndifg,MaxRandomIfg)
    }

    # Check for random seed (if non is chosen, the smartcard will choose one from internal clock)
    if {$SMB_rndseed} {
      set TxStr(ulRandomSeed) $PortFrameArray($TxPort,$SMB_rndseed,randomseed)
    }

    # Check for random framesize interval
    if {$SMB_rndfrmsz} {
      set TxStr(ulMinRandomLength) [expr $PortFrameArray($TxPort,$SMB_rndfrmsz,MinRandomFs) - 4]
      set TxStr(ulMaxRandomLength) [expr $PortFrameArray($TxPort,$SMB_rndfrmsz,MaxRandomFs) - 4]
    }

    # Check for Singleburst / Multiburst
    if {$SMB_multiburst} {
      set TxStr(ulBurstCount) $PortFrameArray($TxPort,$SMB_multiburst,FrmsPerBurst)
      set TxStr(ulInterBurstGap) $PortFrameArray($TxPort,$SMB_multiburst,InterBurstGap)
      set TxStr(ulMultiBurstCount) $PortFrameArray($TxPort,$SMB_multiburst,NumberOfBurst)
      set totalCfgTx [format %u [expr $totalCfgTx + $PortFrameArray($TxPort,$SMB_multiburst,FrmsPerBurst)\
	  * $PortFrameArray($TxPort,$SMB_multiburst,NumberOfBurst)]]
    } else {
      puts "Configuring  $numFrames($TxPort) number of frames"
      set TxStr(ulBurstCount) $numFrames($TxPort)
      set totalCfgTx [format %u [expr $totalCfgTx + $numFrames($TxPort)]]
    }

    if {$SMB_framerate} {
      puts "Setting Port:$txPort, Load:$PortFrameArray($TxPort,$SMB_framerate,load)"
      gt_shaper_setup $txPort $PortFrameArray($TxPort,$SMB_framerate,load)
    }
    # Enable 128 byte user defind payload
    if {$PortFrameArray($TxPort,NoOfStreams) <= 256} {
      set TxStr(ucEnableExtendedPayload) 1
    }

    unset TxStr

    # Set the Preamble Length
    if {[info exist PortFrameArray($TxPort,[expr $frameIndex-1],P)]} {
      if { $PortFrameArray($TxPort,[expr $frameIndex-1],P) != 8} {
	set extraStr(ucPreambleLen) $PortFrameArray($TxPort,[expr $frameIndex-1],P)
      }
    }

    # Add port to Group
    if { $numFrames($TxPort) > 0 } {
      lappend txgroup $TxPort
    }
    ##################################   Done   ##############################
  }

  puts "Port $txgroup are replaying!"

  GTCounterDump {1 2 3 4}


  #########################  Done Replaying and getting counters #############
  exec rm _gt_in_action
  htEcho $ht(chatty) "\n(gt)Finished."

}


proc gt_load_pst { {wantedport all} } {
  global ht
  set magicvalue 106
  if {$wantedport == "-h"} {
    puts "Syntax: gt_load_pst <port>  (or 'all' to load all found PST files)"
    return
  }
  set totalCfgTx 0
#  if { [regexp {src} [exec pwd] match] } {
#    set srcdir [exec pwd]
#    regexp {(/src.+)$} $srcdir match tcdir
#    regexp {^(.+)src(.+)$} [exec pwd] match a b
#    set objdir [append a obj $b]
#    cd $objdir
#  }

  set PstStatusOk [ParcePstFiles PortFrameArray TxPortlist XtraMode $wantedport]

  set XtraMode 1
  if {![info exist TxPortlist]} {
    puts "(fg)Did not find any pst files or they where empty. Hint: Do a 'make clean' and try again."
    exit
  }

  foreach TxPort $TxPortlist {
    set SMB_signature 0
    set SMB_trigger 0
    set SMB_rndifg 0
    set SMB_rndseed 0
    set SMB_rndfrmsz 0
    set SMB_multiburst 0
    set SMB_framerate 0
    set fillbckground 1
    set syncvector 0
    set frameIndex 1
    set frameCount 0
    set waitnow 0

    regexp {0*([0-9]+)} $TxPort match txPort

    if { [info exist numFrames($TxPort)] } {unset numFrames($TxPort)}
    set streamIndex 1
    puts "info exist PortFrameArray($TxPort,$frameIndex)"
    while { [info exist PortFrameArray($TxPort,$frameIndex)]} {
    puts "info exist PortFrameArray($TxPort,$frameIndex)"
      if { [info exist PortFrameArray($TxPort,$frameIndex,F)] && !$XtraMode } {
	set orgFrame $PortFrameArray($TxPort,$frameIndex,F)
	# Stamp frame
	set frmlen [expr [string length $PortFrameArray($TxPort,$frameIndex,F)] / 2]
	if {$frmlen < 128} {
	  # undersize frame
	  set magicindex [expr $frmlen - 4 - 18]
	} else {
	  set magicindex 106
	}
	set txFrame [StampFrame $PortFrameArray($TxPort,$frameIndex,F) $TxPort $frameIndex $magicvalue $magicindex]
      } elseif { [info exist PortFrameArray($TxPort,$frameIndex,F)] && $XtraMode} {
	set orgFrame $PortFrameArray($TxPort,$frameIndex,F)
	# Xtra mode (no stamping)
	set txFrame $PortFrameArray($TxPort,$frameIndex,F)
      } elseif { [info exist PortFrameArray($TxPort,$frameIndex,R)] && $XtraMode} {
	set orgFrame $PortFrameArray($TxPort,$frameIndex,R)
	# Raw frame (no stamping)
	set txFrame $PortFrameArray($TxPort,$frameIndex,R)
      } else {
	# this is a set or wait
      }
      if { !$frameIndex == 0 } {
	#	ConvertToSBports $SBPort($TxPort) hub card port

	if {$fillbckground} {
	  #FillFrameBackground $orgFrame $hub $card $port
	  set fillbckground 0
	}

	# The global SMB parameters can be in any stream, need to remember which
	if {[info exist PortFrameArray($TxPort,$frameIndex,signature)]} {
	  set SMB_signature 1
	  set HistogramActive 1
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,trigger1)]} {
	  set SMB_trigger $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,randomifg)]} {
	  set SMB_rndifg $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,randomseed)]} {
	  set SMB_rndseed $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,randomframesize)]} {
	  set SMB_rndfrmsz $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,multiburst)]} {
	  set SMB_multiburst $frameIndex
	}
	if {[info exist PortFrameArray($TxPort,$frameIndex,framerate)] || [info exist PortFrameArray($TxPort,$frameIndex,load)]} {
	  set SMB_framerate $frameIndex
	}

	## Load stream to Smartbits card ##
	## When using 1 stream per port and the payload is random then traditional mode is used to enable fully random payload
	## after the mac addresses.  Smartmetrics mode only supports random payload after 64 or 128 bytes.

	#	LoadStream $TxPort $txFrame $frameIndex PortFrameArray $hub $card $port
	puts "Found txFrame:$txFrame"
	lappend txFrames $txFrame
	incr streamIndex
	incr frameCount
      }

      if { [info exist PortFrameArray($TxPort,$frameIndex,Sync)]} {
	if {[info exist syncPorts]} {
	  if {[lsearch $syncPorts $TxPort] < 0} { lappend syncPorts $TxPort }
	} else {
	  lappend syncPorts $TxPort
	}
	foreach synclist $PortFrameArray($TxPort,$frameIndex,Sync) {
	  lappend syncvectorlist($TxPort) $synclist
	  set waitnow 1
	}
	#puts "($TxPort):$syncvectorlist($TxPort)"
      }
      # Get the framecount for this port
      if { [info exist PortFrameArray($TxPort,$frameIndex,singleburst)] } {
	set numFrames($TxPort) $PortFrameArray($TxPort,$frameIndex,singleburst)
      }

      incr frameIndex
      if { $waitnow} {
	set frameIndexWaitPorts($TxPort) $frameIndex
	set waitnow 0
	break
      }
    }
    # end while. No more frames (streams) for this port

    #GTLoadFrames $TxPort $txFrames
    return $txFrames
    #    puts "Loading $TxPort: $txFrames"
    # Load the frames to gatwick
    #    gt_loadframes $TxPort $txFrames
    #    set txFrames {}
  }
}


proc GTCounterDump {DutPorts} {
  foreach portnr $DutPorts {
    if [catch {set pstname [glob *$portnr.pst]}] {
      if [catch {set pstname [lindex [glob *.pst] 0]}] {
	set pstname "port"
      }
    }
    regexp {[^0-9]+} $pstname port_interface
    append logname $port_interface [format "%02s" $portnr] ".log"
    set fileid [open $logname w 0666]

    puts $fileid "TxFrames=[gt_read_counter $portnr TX_UNICAST_CNT]"
    puts $fileid "RxFrames=[gt_read_counter $portnr RX_UNICAST_CNT]"
    puts $fileid "TxFrameRate=0"
    puts $fileid "RxFrameRate=0"
    puts $fileid "RxTrigRate=0"
    puts $fileid "RxByteRate=0"
    puts $fileid "RxBytes=[gt_read_counter $portnr RX_IN_BYTES_CNT]"
    puts $fileid "RxTrigger=[gt_read_trigger $portnr]"
    puts $fileid "CRCerrors=[gt_read_counter $portnr RX_CRC_ERR_CNT]"
    puts $fileid "Oversize=[gt_read_counter $portnr RX_OVERSIZE_CNT]"
    puts $fileid "Undersize=[gt_read_counter $portnr RX_UNDERSIZE_CNT]"
    puts $fileid "Align=0"
    puts $fileid "Collision=0"
    puts $fileid "DataBitRate=0"

    close $fileid
    set logname ""
    set pstname ""
  }
}




proc _gt_shaper_setup {portNo {rate 100}} {
  global chip_port_map
  if {$portNo == "-h"} {
    puts "Syntax: gt_shaper_setup <port> <rate in %>. (or '200ppm' to avoid clock difference)"
    return
  }

  # Used to convert port numbers from gui (1..26) to TCL numbers (0,4,8..31).
  set portNo $chip_port_map($portNo)


  if {$rate == "off"} {
    set state 0
    set rate 0
  } else {
    set state 1
  }

  if {$portNo == 0 || $portNo == 4} {
    set rxp(q) "d10_rxp_$portNo port"
    set txp(q) "d10_txp_$portNo port"
    set rxp(p) "d10_rxp_$portNo"
    set txp(p) "d10_txp_$portNo"
  } else {
    set device [expr ($portNo-8)/4]
    set port   [expr ($portNo-8)%4]
    set mac "d4_mac_$device port:$port"
    set rxp(q) "d4_rxp_$device port:$port"
    set txp(q) "d4_txp_$device port:$port"
    set rxp(p) "d4_rxp_$device"
    set txp(p) "d4_txp_$device"
  }

  set GigMode [gw_rd $mac/mode_cfg giga_mode]
  set ClockSel [gw_rd $mac/reset_ctrl tx_clock_sel]

  if {$GigMode} {
    set speed 1000
  } elseif {$ClockSel == 2} {
    set speed 100
  } elseif {$ClockSel == 3} {
    set speed 10
  } else {
    puts "Did not get anything from the mode_cfg assuming 1G"
    set speed 1000
  }

  if {$rate == "200ppm"} {
    if {$speed == 1000} {
      set rate_reg 6553
    } elseif {$speed == 100} {
      set rate_reg 655
    } elseif {$speed == 10} {
      set rate_reg 65
    } else {
      puts "Do not know Speed:$speed"
    }
  } else {
    if {$speed == "10g"} {
      if {$rate != "min" && $rate != "dis"} {
	set rate_reg [expr int(ceil(pow(2, 16) * $rate/100.0))]
	if {$rate_reg > 65535 } {
	  set rate_reg 65535
	}
      } else {
	set rate_reg 1
      }
      echo "Configuring rate register: $rate_reg"
    } else {
      regexp -nocase {(1[0]*)mbps} $speed match speed
      echo "Line speed: $speed"
      if {$rate != "min" && $rate != "dis"} {
	set rate_reg [expr int(ceil(pow(2, 16) * $rate/100.0 * ($speed/10000.0)))]
      } else {
	set rate_reg 1
      }
      echo "Configuring rate register: $rate_reg"
    }
  }


  #Tx-queue system (all queues)
  for {set i 0} {$i < 4 } {incr i} {
    puts "    gw_wr $txp(q)/shaper_cfg:$i shaper_ena   $state"
    gw_wr $txp(q)/shaper_cfg:$i shaper_ena   $state
    gw_wr $txp(q)/shaper_cfg:$i excess_ena   0
    gw_wr $txp(q)/shaper_cfg:$i linerate_ena $state
    gw_wr $txp(q)/shaper_cfg:$i burstsize    $state
    gw_wr $txp(q)/shaper_cfg:$i rate $rate_reg
  }
  puts "device:$device, port:$port Speed:$speed shaped to TxRate $rate_reg ([expr $rate_reg*152600])"

}

proc gt_shaper_setup {portNo {rate 100}} {
  global gtSock portSpeed;

  if {$portNo == "-h"} {
    puts "Syntax: gt_shaper_setup <port> <rate in %>. (or '200ppm' to avoid clock difference)"
    return
  }

  set speed $portSpeed($portNo)

  if {$rate == "off"} {
    set rate 0
  }

  if {$rate == "200ppm"} {
    if {$speed == 1000} {
      set rate_reg 6553
    } elseif {$speed == 100} {
      set rate_reg 655
    } elseif {$speed == 10} {
      set rate_reg 65
    } else {
      puts "Do not know Speed:$speed"
    }
  } else {
    if {$speed == "10G"} {
      if {$rate != "min" && $rate != "dis"} {
	set rate_reg [expr int(ceil(pow(2, 16) * $rate/100.0))]
	if {$rate_reg > 65535 } {
	  set rate_reg 65535
	}
      } else {
	set rate_reg 1
      }
      puts "Configuring rate register: $rate_reg"
    } else {
      regexp -nocase {(1[0]*)mbps} $speed match speed
      puts "Line speed: $speed"
      if {$rate != "min" && $rate != "dis"} {
	set rate_reg [expr int(ceil(pow(2, 16) * $rate/100.0 * ($speed/10000.0)))]
      } else {
	set rate_reg 1
      }
      puts "Configuring rate register: $rate_reg"
    }
  }

  puts "port:$portNo Speed:$speed shaped to TxRate $rate_reg ([expr $rate_reg*152600])"

  puts $gtSock "16 0 $portNo $rate_reg"
  puts "$gtSock 16 0 $portNo $rate_reg"
}

proc gt_add_trigger {portNo dmac} {
  global gtSock;
  puts $gtSock "14 0 $portNo $dmac"
  puts "$gtSock 14 0 $portNo $dmac"
}

proc gt_del_trigger {portNo} {
  global gtSock;
  puts $gtSock "15 0 $portNo"
  puts "$gtSock 15 0 $portNo"
}

proc gt_stimulator_port_mode {speed {dutports 1-24} {dpx fdx} {flowcontrol 0} args} {
  global gtSock;
  if {$speed == "-h"} {
    puts "Syntax:gt_stimulator_port_mode <speed> <dutports> <duplex> <flowcontrol>"
    return
  }
  if {$flowcontrol > 1} { set flowcontrol 1 }
  if {$speed == "ALL" || $speed == "All" || $speed == "all"} { set speed 5  }
  if {$speed == "GMII" || $speed == "1000"} { set speed 3  }
  if {$speed == "MII_100" || $speed == "100"} { set speed 2 }
  if {$speed == "MII_10" || $speed == "10"} { set speed 1 }
  if {$dpx == "fullduplex" || $dpx == "fdx"  || $dpx == "FDX" } { set dpx 1 }
  if {$dpx == "halfduplex" || $dpx == "hdx"  || $dpx == "HDX"} { set dpx 0 }

  set portMask 0
  foreach p $dutports {
    set portMask [expr $portMask + (1<<$p)]
  }
  puts $gtSock "13 0 $portMask $speed $dpx $flowcontrol"
  puts $gtSock "17 0"

}


proc gt_read_counter {portNo {Counters all}} {
  set 1G_cnt {}
  set 10G_cnt {}
  if {$portNo == "-h"} {
    puts "Syntax: gt_read_counter <port> <counter>"
    return
  }

  if {$Counters == "all"} {
    set Counters {  RX_IN_BYTES_CNT  RX_SYMBOL_CARRIER_ERR_CNT  RX_PAUSE_CNT  RX_UNSUP_OPCODE_CNT  RX_OK_BYTES_CNT  RX_BAD_BYTES_CNT  RX_UNICAST_CNT \
	RX_MULTICAST_CNT RX_BROADCAST_CNT RX_CRC_ERR_CNT  RX_UNDERSIZE_CNT RX_FRAGMENTS_CNT  \
	RX_OUT_OF_RANGE_LENGTH_ERR_CNT RX_OVERSIZE_CNT RX_JABBERS_CNT RX_SIZE64_CNT RX_SIZE65TO127_CNT RX_SIZE128TO255_CNT RX_SIZE256TO511_CNT \
	RX_SIZE512TO1023_CNT RX_SIZE1024TO1518_CNT RX_SIZE1519TOMAX_CNT TX_OUT_BYTES_CNT TX_PAUSE_CNT TX_OK_BYTES_CNT TX_UNICAST_CNT TX_MULTICAST_CNT \
	TX_BROADCAST_CNT   TX_SIZE64_CNT TX_SIZE65TO127_CNT \
	TX_SIZE128TO255_CNT TX_SIZE256TO511_CNT TX_SIZE512TO1023_CNT TX_SIZE1024TO1518_CNT TX_SIZE1519TOMAX_CNT }

    set 1G_cnt { TX_MULTI_COLL_CNT TX_LATE_COLL_CNT TX_XCOLL_CNT RX_ALIGNMENT_ERR_CNT }
    set 10G_cnt {}
  }

  if {$portNo == 25 || $portNo == 26} {
    if {$Counters != "all"} {
      return [gw_rd -fu d10_se_$portNo $Counters]
    } else {
      foreach cnt $Counters {
	puts "$cnt:[gw_rd -fu d10_se_$portNo $cnt]"
      }
    }
  } else {
    set device [expr ($portNo)/4]
    set port   [expr ($portNo)%4]
    set mac "d4_se_$device port:$port"
    if {$Counters != "all" && [llength $Counters] == 1} {
      return [gw_rd -fu $mac/$Counters]
    } else {
      foreach extracnt $1G_cnt {
	lappend Counters $extracnt
      }
      foreach cnt $Counters {
	puts "$cnt:[gw_rd -fu $mac/$cnt]"

      }
    }
  }

  set portnr 1
  foreach device {0x2B 0x2F 0x33 0x37 0x3B 0x3F} {
    # RX_UNICAST_CNT
    foreach port { 0x06 0x46 0x86 0xC6} {
      puts "port:$portnr [gw_rd -wr -fu $device $port]"
      incr portnr
    }
  }

  set portnr 1
  foreach device {0x2B 0x2F 0x33 0x37 0x3B 0x3F} {
    # TX_UNICAST_CNT
    foreach port { 0x1B 0x5B 0x9B 0xDB} {
      #   puts "port:$portnr [gw_rd -fu -wr $device $port]"
      #   incr portnr
    }
  }

}

proc gt_init_done {} {
  global env ht chassis
  set mtfile [open _gt_in_action w 0666]
  close $mtfile
  set loglevel "chatty"
  exec $env(EXB_DESIGN_TOP)/src/testbench/exb_fg_tcllib/start_gt_process.tcl $loglevel &
}

proc gt_run_until_pst_done {} {
  after 1000
  while { 1 } {
    if { ![file exist _gt_in_action] } { break }
    after 1000
  }
}

proc gt_cpu_run args {
  if {$args == "-h"} {
    puts "Syntax: gt_cpu_run <menu item at the gt_program>"
    puts "Executes the program at the genie board"
    return
  }

  return [cpu_run "/mnt/userflash/projects/gw_eval/fast_services/screening $args"]
}

proc gt_connect {ip} {
  global gtSock;

  set gtSock [socket $ip 9999]
  fconfigure $gtSock -buffering line -blocking off
  puts $gtSock "4 0 [format "%lu" 0xffffffff]"
}

proc gt_init { portMask } {
  set mask 0
  set portMask [get_range $portMask]
  foreach p $portMask {
    set mask [expr $mask + [expr 1 << $p]]
  }
  global gtSock;
  puts $gtSock "1 0 [format "%d" $mask]"
}

proc gt_loadframe { port frameList } {
  global gtSock;
  gt_init [expr 1<<$port]
  puts $gtSock "2 0 $port $frameList"
  puts "(gt_loadframe)$gtSock 2 0 $port $frameList"
}

proc gt_start { portMask count } {
  global gtSock;
  set mask 0
  set portMask [get_range $portMask]
  foreach p $portMask {
    set mask [expr $mask + [expr 1 << $p]]
  }

  puts $gtSock "3 0 $mask $count"
}

proc gt_stop { portMask } {
  global gtSock;
  set mask 0
  set portMask [get_range $portMask]
  foreach p $portMask {
    set mask [expr $mask + [expr 1 << $p]]
  }
  puts $gtSock "4 0 $mask"
  puts "$gtSock 4 0 $mask"
}

proc gt_show_counters {portMask} {
  global gtSock;
#  puts "Counters for portmask $portMask"
  puts $gtSock "7 0 [format "%d" $portMask]"
  set s ""
  update
  set s [gets $gtSock]
  while { [string match *\;* $s] == 0 } {
    set s [gets $gtSock]
    update
  }
  return $s
}

proc gt_clear_counters {portMask} {
  global gtSock;
  puts "Clear counters for portmask $portMask"
  puts $gtSock "6 0 [format "%d" $portMask]"
  update
}

proc GTGetCounters {port} {
  global gtSock;
  set notdone 10
  puts $gtSock "7 0 $port"
  after 50
  update
  while {$notdone} {
    while { [set s [gets $gtSock]] != "" } {
      append cnt $s
      append cnt "\n"
    }
    set notdone [expr $notdone - 1]
    update
    after 50
  }
  return $cnt
}

proc gt_show_all_counters {args} {
  gt_show_counters 0xffffffff
}

set update_info_nested_calls 0
proc gt_update_info {} {
  global gtSock cnt_string portSpeed update_info_nested_calls tester;

  after 2000 gt_update_info

  # Prevent infinite loop
  if { $update_info_nested_calls == 0 } {
    set update_info_nested_calls 1

    if {$tester == "gt48"} {
      set pMax 48
    } else {
      set pMax 26
      set chipNo 0
    }

    if { $gtSock != -1 } {
      #    puts "gt_update_info"
      # Get counters
      set cnt_string [gt_show_counters 0xffffffff]
      # Get Link status
      set portMask 0xffffffff
      puts $gtSock "12 0 [format "%d" $portMask]"
      set s ""
      update
      set s [gets $gtSock]
      while { [string match *\;* $s] == 0 } {
	set s [gets $gtSock]
	update
      }

      # Update graphics
      #    set result [string trim $s \;]
      for {set i 1} {$i<=$pMax} {incr i} {
	if {$tester == "gt48" && $i>24} {
	  set tNo 1
	} else {
	  set tNo 0
	}
	update
	if {[regexp "#S$i:(\[0-9/]+)" $s match speed]} {
	  # Update speed status
	  speed_change $tNo $i $speed blue
	  set portSpeed($i) $speed
	}
	update
	if {[regexp "#D$i:(\[a-zA-Z]+)" $s match duplex]} {
	  # Update duplex status
	  duplex_change $tNo $i $duplex black
	}
	update
	if {[regexp "#RX$i:(\[0-1]+)" $s match rx]} {
	  # Update rx status
	  if {$rx} {
	    led_on $tNo $i rxled green
	  } else {
	    led_on $tNo $i rxled grey
	  }
	}
	update
	if {[regexp "#TX$i:(\[0-1]+)" $s match tx]} {
	  # Update tx status
	  if {$tx} {
	    led_on $tNo $i txled green
	  } else {
	    led_on $tNo $i txled grey
	  }
	}
	update
	if {[regexp "#TRIG$i:(\[0-1]+)" $s match trigger]} {
	  # Update trigger status
	  if {$trigger} {
	    led_on $tNo $i trigled orange
	  } else {
	    led_on $tNo $i trigled grey
	  }
	}
      }

      if {[regexp "#L:(\[xA-Fa-f0-9]+)" $s match result]} {
	#      puts "LinkStatus: $result"
	for {set i 1} {$i<=24} {incr i} {
	  set tNo 0
	  update
	  set link [expr ($result>>[expr $i-1]) & 0x1 ]
	  if { $link  } {
	    #	  puts [format "(PhyAddr.:%02d  1G): Link up" $portNo]
	    led_on $tNo $i linkled green
	  } else {
	    #	  puts [format "(PhyAddr.:%02d  1G): Link down" $portNo]
	    led_on $tNo $i linkled yellow
	  }
	}
      }

      if {[regexp "#L1:(\[xA-Fa-f0-9]+)" $s match result]} {
	#      puts "LinkStatus: $result"
	for {set i 25} {$i<=48} {incr i} {
	  set tNo 1
	  update
	  set link [expr ($result>> [expr $i - 25]) & 0x1 ]
	  if { $link  } {
	    #	  puts [format "(PhyAddr.:%02d  1G): Link up" $portNo]
	    led_on $tNo $i linkled green
	  } else {
	    #	  puts [format "(PhyAddr.:%02d  1G): Link down" $portNo]
	    led_on $tNo $i linkled yellow
	  }
	}
      }
    }
    set update_info_nested_calls 0
  }
}

proc GTFindCntValue {port cnt string} {
  if (![regexp "#$port:$cnt:(\[0-9\]+)" $string match cnt_value]) {
    puts "Did not find counter:$cnt"
  } else {
    return $cnt_value
  }
}

proc get_range {range} {

  #   split every comma-seperated element
  foreach element [ split $range , ] {

    # To support lists, checks are also made on spaces.
    foreach space_element [ split $element " "] {
      if { $space_element != ""  && $space_element != " " } {
	#   split the element where (and if) a dash is present
	set num_range [ split $space_element - ]

	# retrieve the lower- and upper limit from the _range
	# ( if no _range (i.e. no dash) is specified in the
	#   current element from_num and to_num are equal )

	set from_num [ lindex $num_range 0 ]
	set to_num   [ lindex $num_range end ]


	# sort from_num and to_num in ascending order
	if { $from_num > $to_num } {
	  set tmp_num  $from_num
	  set from_num $to_num
	  set to_num $tmp_num
	}

	# generate the range and append to num_list
	for {set num $from_num } {$num <= $to_num } {incr num 1} {
	  lappend num_list [ expr int($num) ]
	}
      }
    }
  }

  return $num_list
}

proc ParcePstFiles { portarray portlist xtramode port} {
  global ht
  upvar $portarray _portarray
  upvar $portlist _portlist
  upvar $xtramode _xtramode

  set nextframeOk 1
  set _xtramode 0

  if {[ catch {set portnames [lsort [glob *.pst]]}] }	{
    # No *.pst file found, script will go directly to capture mode

    puts "No *.pst file found"
    return 0
  }
  set portnames $port
  foreach portname $portnames {
    # Each frame found in the pst file is given an index-number
    set frameIndex 0
    # remove the prefixed 0 to avoid the number to be octel
    #regexp {0*([0-9]+)} $portname match portnr
    if {![regexp {([0-9]+).pst} $portname match portnr]} {
      set portnr 00
    }


    #lappend _portlist $portnr
    set portFileId [open $portname r]
    foreach line [split [read $portFileId] \n] {
      set cmd ""
      regexp {^[A-Z]} $line cmd
      switch $cmd {
	T { ;# 'T' = tag
	  if {$nextframeOk} {
	    incr frameIndex
	    set nextframeOk 0
	    set _portarray($portnr,$frameIndex) 1
	  }
	  set pktgap ""
	  regexp {[A-Z] ([^#]+)} $line match _portarray($portnr,$frameIndex,T)
        }
	G { ;# 'G' = gap
	  if {$nextframeOk} {
	    incr frameIndex
	    set nextframeOk 0
	    set _portarray($portnr,$frameIndex) 1
	  }
	  regexp {[A-Z] ([^#]+)} $line match pktgap_temp
	  append pktgap $pktgap_temp
	  set _portarray($portnr,$frameIndex,G) [expr [string length $pktgap] / 2 * 8]
	}
	P { ;# P = preamble
	  if {$nextframeOk} {
	    incr frameIndex
	    set nextframeOk 0
	    set _portarray($portnr,$frameIndex) 1
	  }
	  regexp {[A-Z] ([^#]+)} $line match preamble
	  # Preamble can be set between 4 and 16 bytes
	  if {[expr [string length $preamble] / 2] > 3 && [expr [string length $preamble] / 2] < 17 } {
	    set _portarray($portnr,$frameIndex,P) [expr [string length $preamble] / 2]
	  } else {
	    puts "[expr [string length $preamble] / 2] byte preamble is out of range. Use 4-16 bytes."
	  }

	}
	R { ;# R = frame bytes for raw frame
	  set nextframeOk 1
	  regexp {[A-Z] ([^#]+)} $line match R_data
	  append _portarray($portnr,$frameIndex,R) [string trim $R_data]
        }
	F { ;# F = frame bytes for stamped frame
	  set nextframeOk 1
	  regexp {[A-Z] ([^#]+)} $line match F_data
	  append _portarray($portnr,$frameIndex,F) [string trim $F_data]
        }
	E { ;# E  = Port mask, expect statement
        }

	A  { ;# A = Advanced
	  puts "Can't use A (Advance). Skipping..."
        }

	S { ;# S = set bits in sync vector
	  regexp {([A-Z] [^#]+)} $line match S_data
	  lappend _portarray($portnr,$frameIndex,Sync) $S_data
        }

	W { ;# W = Wait until bits in sync vector
	  regexp {([A-Z] [^#]+)} $line match W_data
	  lappend _portarray($portnr,$frameIndex,Sync) $W_data
        }

	X { ;# X = Xtra information to Smartbits
 	  regexp {X ([^#]+)} $line match X_data
	  #puts "($portname)Found: $X_data"
	  while {$X_data != "" } {
	    #regexp (\[a-z0-9\]+)=(\[a-z0-9\]+),?(.*) $X_data match cmd value X_data
	    if {[regexp {([a-z0-9_-]+)(?:\[([A-Za-z0-9.]+)[ ,|-]*([A-Za-z0-9-]+)?[ ,|-]*([_A-Za-z0-9]+)?\],?)?(.*)} $X_data match cmd subcmd1 subcmd2 subcmd3 X_data]} {
	      #puts "match:$match\n cmd:$cmd\n subcmd1:$subcmd1\n subcmd2:$subcmd2\n subcmd3:$subcmd3\n X_data:$X_data"
	      set _xtramode 1
	      switch $cmd {
		multiburst { ;# Number of TX frames
		  if {$subcmd1 > 0 && $subcmd1 < 2147483640} {
		    lappend _portarray($portnr,$frameIndex,multiburst) 1
		    lappend _portarray($portnr,$frameIndex,FrmsPerBurst) $subcmd1
		    lappend _portarray($portnr,$frameIndex,NumberOfBurst) $subcmd2
		    lappend _portarray($portnr,$frameIndex,InterBurstGap) $subcmd3

		  } else {
		    puts "$cmd values ($subcmd1,$subcmd2,$subcmd3) are out of range"
		    ExitNow
		  }
		}
		singleburst { ;# Number of TX frames
		  if {$subcmd1 >= 0 && $subcmd1 < 2147483640} {
		    lappend _portarray($portnr,$frameIndex,singleburst) $subcmd1
		  } else {
		    puts "'$subcmd1' frames is out of range"
		    ExitNow
		  }
		}
		randomframesize { ;# Frame size
		  if {$subcmd1 > 39 && $subcmd1 < 16385 && $subcmd2 > 39 && $subcmd2 < 16385 } {
		    lappend _portarray($portnr,$frameIndex,randomframesize) 1
		    lappend _portarray($portnr,$frameIndex,MinRandomFs) $subcmd1
		    lappend _portarray($portnr,$frameIndex,MaxRandomFs) $subcmd2
		  } else {
		    puts "Don't know sub-values for '$cmd'"
		    ExitNow
		  }

		}

		trigger1 { ;# Trigger 1
		  if {[regexp {\-} $subcmd2]} {
		    while {1} {
		      regexp {([a-fA-F0-9]+)(.*)} $subcmd2 match byte subcmd2
		      append mac $byte
		      if {$subcmd2 == ""} { break }
		    }
		    set subcmd2 $mac
		    set mac ""
		  }
		  if {$subcmd1 >= 0 && [string length $subcmd2] <= 12 } {
		    lappend _portarray($portnr,$frameIndex,trig1Offset) $subcmd1
		    lappend _portarray($portnr,$frameIndex,trigger1) $subcmd2
		  } else {
		    puts "$subcmd1 or $subcmd2 are out of range for '$cmd'"
		    ExitNow
		  }
		}
		trigger2 { ;# Trigger 2
		  if {[regexp {\-} $subcmd2]} {
		    while {1} {
		      regexp {([a-fA-F0-9]+)(.*)} $subcmd2 match byte subcmd2
		      append mac $byte
		      if {$subcmd2 == ""} { break }
		    }
		    set subcmd2 $mac
		    set mac ""
		  }
		  if {$subcmd1 >= 0 && [string length $subcmd2] <= 12 && ($subcmd3 == "and" || $subcmd3 == "or")} {
		    lappend _portarray($portnr,$frameIndex,trigger2) $subcmd2
		    lappend _portarray($portnr,$frameIndex,trig2Offset) $subcmd1
		    lappend _portarray($portnr,$frameIndex,depend) $subcmd3

		  } else {
		    puts "$subcmd1 or $subcmd2 or $subcmd3 are out of range for '$cmd'"
		    ExitNow
		  }

		}
		payload { ;# Payload description
		  if {$subcmd1 == "random" || $subcmd1 == "totalrandom"} {
		    if {$subcmd1 == "random"} {
		      lappend _portarray($portnr,$frameIndex,payloadrandom) 1
		    } else {
		      lappend _portarray($portnr,$frameIndex,totalrandom) 1
		    }
		  } else {
		    puts "Don't know '$subcmd1' for '$cmd'"
		    ExitNow
		  }
	        }
		errorgeneration { ;# Generate error
		  if {$subcmd1 == "crc" || $subcmd1 == "ipchecksum" || $subcmd1 == "iplength"|| $subcmd1 == "integrity"} {
		    lappend _portarray($portnr,$frameIndex,errorgeneration) $subcmd1
		  } else {
		    puts "Don't know '$subcmd1' for $cmd"
		    ExitNow
		  }
		}
		randomifg { ;# Random interframe gap
		  if {$subcmd1 > 0 && $subcmd2 > 0} {
		    lappend _portarray($portnr,$frameIndex,randomifg) 1
		    lappend _portarray($portnr,$frameIndex,MinRandomIfg) $subcmd1
		    lappend _portarray($portnr,$frameIndex,MaxRandomIfg) $subcmd2
		  } else {
		    puts "$subcmd1 or $subcmd2 are out of range for '$cmd'"
		    ExitNow
		  }
		}

		randomseed { ;# Random interframe gap
		  if {$subcmd1 > 0} {
		    lappend _portarray($portnr,$frameIndex,randomseed) $subcmd1
		  } else {
		    puts "$subcmd1 is of range for '$cmd'"
		    ExitNow
		  }
		}
		cyclicsip { ;# Cyclic source IP, [count,step,offset]
		  if { ![info exist subcmd1] } {
		    set subcmd1 0
		  }
		  if { ![info exist subcmd2] } {
		    set subcmd2 1
		  }
		  if { ![info exist subcmd3] } {
		    set subcmd3 0
		  }
		  if {$subcmd1 >= 0 && $subcmd2 <= 255 && $subcmd3 < 32 } {
		    lappend _portarray($portnr,$frameIndex,SipCyclic) 1
		    lappend _portarray($portnr,$frameIndex,SipCyclicCount) $subcmd1
		    lappend _portarray($portnr,$frameIndex,SipCyclicStep) $subcmd2
		    lappend _portarray($portnr,$frameIndex,SipCyclicOffset) $subcmd3
		  } else {
		    puts "$subcmd1 or $subcmd2 or $subcmd3 are out of range for '$cmd'"
		    ExitNow
		  }

		}

		cyclicdip { ;# Cyclic dest IP, [count,step,offset]
		  if { ![info exist subcmd1] } {
		    set subcmd1 0 ;# count
		  }
		  if { ![info exist subcmd2] } {
		    set subcmd2 1 ;#step
		  }
		  if { ![info exist subcmd3] } {
		    set subcmd3 32 ;#offset
		  }
		  if {$subcmd1 == ""} {
		    set subcmd1 0 ;# count
		    set subcmd2 1 ;#step
		    set subcmd3 32 ;#offset
		  }
		  if {$subcmd1 >= 0 && $subcmd2 <= 255 && $subcmd3 <= 32 } {
		    lappend _portarray($portnr,$frameIndex,DipCyclic) 1
		    lappend _portarray($portnr,$frameIndex,DipCyclicCount) $subcmd1
		    lappend _portarray($portnr,$frameIndex,DipCyclicStep) $subcmd2
		    lappend _portarray($portnr,$frameIndex,DipCyclicOffset) $subcmd3
		  } else {
		    puts "$subcmd1 or $subcmd2 or $subcmd3 are out of range for '$cmd'"
		    ExitNow
		  }

		}
		subnetmask { ;# Subnetmask in bits
		  if {$subcmd1 < 32 } {
		    lappend _portarray($portnr,$frameIndex,SubnetMask) $subcmd1
		  } else {
		    puts "$subcmd1 is out of range for '$cmd'"
		  }
		}

		vfd1 { ;# Variable field descriptor 1 [offset,length,mode]
		  if { ![info exist subcmd1] } {
		    puts "Offset needed for vfd1"
		    ExitNow
		  }
		  if { ![info exist subcmd2] } {
		    htEcho $ht(chatty) "Length needed for vfd1"
		    ExitNow
		  }
		  if { ![info exist subcmd3] } {
		    set subcmd3 incr ;#offset
		  }

		  if {$subcmd1 <= 512 && $subcmd2 <= 6 && ($subcmd3 == "incr" || $subcmd3 == "decr" || $subcmd3 == "random" || $subcmd3 == "static")} {
		    lappend _portarray($portnr,$frameIndex,vfd1) 1
		    lappend _portarray($portnr,$frameIndex,vfd1Offset) $subcmd1
		    lappend _portarray($portnr,$frameIndex,vfd1Length) $subcmd2
		    lappend _portarray($portnr,$frameIndex,vfd1Mode) $subcmd3
		  } else {
		    puts "$subcmd1 or $subcmd2 or $subcmd3 are out of range for '$cmd'"
		    ExitNow
		  }
		}

		vfd2 { ;# Variable field descriptor 1 [offset,length,mode]
		  if { ![info exist subcmd1] } {
		    puts "Offset needed for vfd2"
		    ExitNow
		  }
		  if { ![info exist subcmd2] } {
		    puts "Length needed for vfd2"
		    ExitNow
		  }
		  if { ![info exist subcmd3] } {
		    set subcmd3 incr ;#offset
		  }

		  if {$subcmd1 <= 512 && $subcmd2 <= 6 && ($subcmd3 == "incr" || $subcmd3 == "decr" || $subcmd3 == "random" || $subcmd3 == "static")} {
		    lappend _portarray($portnr,$frameIndex,vfd2) 1
		    lappend _portarray($portnr,$frameIndex,vfd2Offset) $subcmd1
		    lappend _portarray($portnr,$frameIndex,vfd2Length) $subcmd2
		    lappend _portarray($portnr,$frameIndex,vfd2Mode) $subcmd3
		  } else {
		    puts "$subcmd1 or $subcmd2 or $subcmd3 are out of range for '$cmd'"
		    ExitNow
		  }
		}

		framerate { ;# Frame rate
		  if {1} {
		    lappend _portarray($portnr,$frameIndex,framerate) $subcmd1
		  } else {
		    puts "$subcmd1 or $subcmd2 or $subcmd3 are out of range for '$cmd'"
		    ExitNow
		  }
		}

		load { ;# Frame rate
		  if {1} {
		    lappend _portarray($portnr,$frameIndex,load) $subcmd1
		  } else {
		    puts "$subcmd1 or $subcmd2 or $subcmd3 are out of range for '$cmd'"
		    ExitNow
		  }
		}

		signature { ;# Stamp frame with a signature
		  lappend _portarray($portnr,$frameIndex,signature) 1
	        }

		forceipstruc { ;# Force the use of IP structures
		  lappend _portarray($portnr,$frameIndex,forceip) 1
	        }

	        streamframeloss { ;# Allow some frameloss for stream
	        	lappend _portarray($portnr,$frameIndex,streamframeloss) 1
	        	lappend _portarray($portnr,$frameIndex,streamframeloss_min) $subcmd1
	        	lappend _portarray($portnr,$frameIndex,streamframeloss_max) $subcmd2
		  # This info is only for chkports.
		}
	        portframeloss { ;# Allow some frameloss for port
		  # This info is only for chkports.
		}
	        expdatabitrate { ;# The receive data bit rate
		  # This info is only for chkports.
		}
	        exptrigger { ;# Allow some frameloss for port
		  # This info is only for chkports.
		}
	        exprcvrate { ;# The receive frame rate
		  # This info is only for chkports.
		}
	        exptrigrate { ;# The receive trigrate
		  # This info is only for chkports.
		}
		latency { ;# Sets limits for latency
		# This info is only for chkports.
	        }
		txexpectrate { ;# Expect this tx rate
		# This info is only for chkports.
	        }
		count_only_trigger { ;# Count only triggers
		# This info is only for chkports.
	        }
		count_only_triggers { ;# Count only triggers
		# This info is only for chkports.
	        }
		count_only_signature { ;# Count only signatures
		# This info is only for chkports.
	        }
		count_only_signatures { ;# Count only signatures
		# This info is only for chkports.
	        }
		ignore_transmit { ;# Ignore transmit count
		# This info is only for chkports.
	        }
		ignore_all { ;# Ignore all
		# This info is only for chkports.
	        }
		ignore_ip_checksum { ;# Ignore ip chksum
		# This info is only for chkports.
	        }
	        collisions { ;# Expect these collisions
		  # This info is only for chkports.
		}
		use_txtrigger_cnt { ;# Use TXtrigger counter to get number of Tx frames
		# This info is only for chkports.
	        }
  	        default {
		  if {$cmd != ""} {
		    puts "(fg)Found '$cmd' in your 'Xtra' statement, are you sure you got it right?"
		    ExitNow
		  }
	      }

	    }
	  } else {
	    puts "Illegal argument in 'X':$X_data"
	  }
	  if {[info exist subcmd1]} {unset subcmd1}
	  if {[info exist subcmd2]} {unset subcmd2}
	  if {[info exist subcmd3]} {unset subcmd3}
	}
      }

      default {
	if {$cmd != ""} {
	  puts "$cmd not found, need to update parser function!"
	}
      }
    }
  }
    if { $frameIndex > 0 } {
      lappend _portlist $portnr
    }
    lappend _portarray($portnr,NoOfStreams) $frameIndex
    close $portFileId
  }
  return 1
}

################################################################################
