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
# $Log: stc_library.tcl,v $
# Revision 1.30  2018/02/23 13:16:47  vdeep
# small fix to correct the port call
#
# Revision 1.29  2017/12/06 06:11:21  vdeep
# Changes required for DX2 card to work
#
# Revision 1.28  2017/11/30 14:08:56  vdeep
# Bug 20956 - STC: first stream always sends one frame irrespective of the size
#
# Revision 1.27  2017/07/31 09:48:11  vdeep
# Removing preamble from capture data and increasing the captured frame size
#
# Revision 1.26  2017/01/24 09:12:55  vdeep
# Fix the load issue
#
# Revision 1.25  2017/01/19 14:10:33  ravikirana
# Added "analyzerList" global variable to get list of analyzers for using it in SmbStop proc
#
# Revision 1.24  2017/01/17 06:33:25  vdeep
# Removing FCS from frame in Xtra mode
#
# Revision 1.23  2017/01/12 07:24:35  vdeep
# Fix to configure and start analyzer once
#
# Revision 1.22  2017/01/11 08:37:50  vdeep
# IFG fix to match the new version APIs
#
# Revision 1.21  2016/12/22 11:17:11  vdeep
# Fixed CRC issue in Xtra mode
#
# Revision 1.20  2016/12/21 12:27:04  vdeep
# Fixed the CRC issue in native mode
#
# Revision 1.19  2016/12/08 10:59:00  vdeep
# Setting port load by default to 100%
#
# Revision 1.18  2016/10/21 11:02:41  vdeep
# Added a fix to remove CRC from the frames sent in custom mode
#
# Revision 1.17  2016/04/22 13:07:32  vdeep
# Fixed the wrong variable call in VFD
#
# Revision 1.16  2015/12/23 14:10:21  vdeep
# Fixes for some small issues in the library
#
# Revision 1.15  2015/09/08 11:02:03  mjain
# fixed sync vector issue BZ-18425
#
# Revision 1.14  2014/10/20 10:47:21  ktholu
# Fixed random sized frame generation logic
#
# Revision 1.13  2014/06/23 05:33:17  vdeep
# Checking in the code for implementing VFDs in Xtra mode
#
# Revision 1.12  2014/06/12 13:05:58  vdeep
# Trigger configurations added for Xtra mode
#
# Revision 1.11  2014/06/12 06:42:53  vdeep
# Fixed a smal bug with random payload
#
# Revision 1.10  2014/06/02 09:40:09  vdeep
# Added CRC error generation code
#
# Revision 1.9  2014/04/29 10:50:48  vdeep
# Fixed an error seen if in single burst burst size is set to zero
#
# Revision 1.8  2014/04/29 09:03:10  vdeep
# Fixed the problem of zero burst size when stream contains only one frame
#
# Revision 1.7  2014/04/01 12:23:18  vdeep
# Small fix to convert into bytes the inter burst gap value
#
# Revision 1.6  2014/04/01 09:14:13  vdeep
# Bug#14605 - Inter Burst Gap is not working for Multiburst mode for STC
#
# Revision 1.5  2014/03/27 07:29:53  vdeep
# Fixed a bug in Xtra mode where etype is not recognized
#
# Revision 1.4  2014/03/05 12:40:08  nkolla
# Removing FCS from the captured frame
#
# Revision 1.3  2014/03/05 11:56:48  nkolla
# fixed native mode issues
#
# Revision 1.2  2013/02/18 07:29:21  vdeep
# Made few changes for native mode
#
# Revision 1.1  2013/02/07 09:50:48  vdeep
# Integrating STC
#


# ============================================================================
# proc StartGen
# Description:
# Main procedure
# - Parse PST files
# - Prepare frame capture (if chosen)
# - Load and Transmit frames defined in PST files
# - Dump FG counters to LOG files
# ============================================================================

proc StartGen {} {
  global ht chassis SBPort DutPorts displayCaptureData

  ######################### Set port speeds if port setting file exists #######
  if {[file exists port_setting.tcl]} {
    d_stc $DutPorts SBPort
  }

  ######################### Parse PST files ####################
  # The TxPortlist has a list over portxx.pst ports found in the obj directory
  # The PortFrameArray is an Array with (PortIndex,FrameIndex,<CommandCharacter>)
  # If "PstStatusOk" returns 0, then the smartbits is set to capture mode  (no transmit)
  set PstStatusOk [ParcePstFiles PortFrameArray TxPortlist XtraMode Xtramode_spl]
#	 htEcho $ht(chatty) "TxPortlist is $TxPortlist for first time on top"

  if {![info exist TxPortlist]} {
    htEcho $ht(chatty) "(fg)Did not find any pst files or they where empty. Hint: Do a 'make clean' and try again."
    ExitNow
  }
  ######################### Valdidate ports chosen ####################
  # Make sure that the port pst files found have a link to STC port
  # This link is provided in the hw.cfg file
  if { $PstStatusOk } {
    foreach DutPort $TxPortlist {
      if {![info exist SBPort($DutPort)]} {
        htEcho $ht(chatty) "(fg)You have defined frames for Port '$DutPort' in the PST files but not in your 'hw_cfg.tcl' file."
        htEcho $ht(chatty) "(fg)Correct this."
        ExitNow
      }
    }
  }

  #########################  Start Capture  #####################
  if {!$XtraMode} {
    # Native mode, all frames are captured and logged
    StartSBCapture SBPort
  }

  ######################## Create a semaphore #################
  set mtfile [open _fg_in_action w 0666]
  close $mtfile

  #########  Generate frames or jump directly to capture mode  ###########
  if {$PstStatusOk} {
    htEcho $ht(quiet) "(fg)Loading frames."
    TransmitPstFrames PortFrameArray $TxPortlist $XtraMode 
  } else {
    CaptureOnly  ;# This will be defined for STC later
  }

  #########################  Stop Capture  #####################
  if {!$XtraMode} {
    # Native mode, all frames are captured and logged
    StopSBCapture SBPort
  }

  if {$XtraMode} {
    GetStcCounters $DutPorts SBPort 1
  } else {
    GetCapturedFrames $DutPorts $displayCaptureData 1 SBPort
  }

  #########################  Disconnect STC ###########################
  DisconnectStc $DutPorts SBPort

  #########################  Remove file 'block'  #####################
  exec rm _fg_in_action
#  file delete _fg_in_action -force
  htEcho $ht(chatty) "\n(fg)Finished."

}


# ============================================================================
#
#  Functionname : TransmitPstFrames
#
#  Parameters   : portarray TxPortlist sbports
#
#  Description  : Transmits frames defined in the portarray and TX ports defined in TxPortlist
#                                                                       Syncvectors are supported.
#
#
#  Returns      :
#
#  Author       : vdeep
#
# ============================================================================

proc TransmitPstFrames { portarray TxPortlist  XtraMode } {
  global DutPorts StcPorts SBPort ht

  upvar $portarray PortFrameArray

  set totalCfgTx 0
  set frameCount 0
  set synccount 0
  set waitnow 0
  set magicvalue 2512
  set firsttime 1
  set stamp_position 106 ;# (128-4-18)
  set unik_framesize 128
  set inform_about_chkport 1
  set generatorList ""

#Clear all ports statistics
  foreach dutport $DutPorts {
    set portIndex [lindex $SBPort($dutport) 3]
    stc::perform ResultsClearAll -PortList $portIndex
  }

  foreach TxPort $TxPortlist { set NoOfSync($TxPort) 0 }
  if {$PortFrameArray($TxPort,NoOfStreams) > 256 } {
    if {$PortFrameArray($TxPort,NoOfStreams) <= 512 } {
      htEcho $ht(chatty)  "(fg)Enabling support for 512 streams and decreasing unique payload from 128 to 64 bytes."
      set stamp_position 42 ;# (64-4-18)
      set unik_framesize 64
    } else {
      htEcho $ht(chatty)  "(fg)Hovsa! Max support for 512 streams."
      ExitNow
    }
  }
  while {[info exist TxPortlist]} {
    foreach TxPort $TxPortlist {
      set SMB_signature false
      set SMB_trigger 0
      set SMB_rndifg 0
      set SMB_rndseed 0
      set SMB_rndfrmsz 0
      set SMB_multiburst 0
      set SMB_framerate 0
      set fillcommonbckground 1 ;# Fill background with the first frame
      set fillbckground 0       ;# Fill background with the current frame
      set totalload 0
      set foundframe 0
      set interFrameGap 12
      set randomSeed 10900842
      set portIndex [lindex $SBPort($TxPort) 3]
      if {[info exist frameIndexWaitPorts($TxPort)]} {
        set frameIndex $frameIndexWaitPorts($TxPort)
        incr NoOfSync($TxPort)
        set fillcommonbckground 0
        set fillbckground 1     ;# After set/wait the background is updated with the current frame
      } else {
        set syncvector 0
        set frameIndex 0          ;# Counts (index to) all frames (ignores set/waits)
      }
      if { [info exist numFrames($TxPort)] } {unset numFrames($TxPort)}
      set streamIndex 1           ;# Counts (index to) frames within the  set/wait scope
      if {![info exist PortFrameArray($TxPort,0,Sync)] && ![info exist frameIndexWaitPorts($TxPort)]} { set frameIndex 1 }
      while { [info exist PortFrameArray($TxPort,$frameIndex)] || $frameIndex == 0 } {
        set foundframe 1
        set _set_or_wait_flag 0
        if { [info exist PortFrameArray($TxPort,$frameIndex,F)] && !$XtraMode } {
          set orgFrame $PortFrameArray($TxPort,$frameIndex,F)
          # Stamp frame at position (frmsize-22). If frmsize is above 128 then the position is set to 106 (128-4-18)
          set frmlen [expr [string length $PortFrameArray($TxPort,$frameIndex,F)] / 2]
          if {$frmlen <= $unik_framesize} {
            set magicindex [expr $frmlen - 4 - 18]
          } else {
            set magicindex $stamp_position
          }
          set txFrame [StampFrame $PortFrameArray($TxPort,$frameIndex,F) $TxPort $frameIndex $magicvalue $magicindex]
        } elseif { [info exist PortFrameArray($TxPort,$frameIndex,R)] && !$XtraMode } {
          set orgFrame $PortFrameArray($TxPort,$frameIndex,R)
          set txFrame $PortFrameArray($TxPort,$frameIndex,R)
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
          set _set_or_wait_flag 1
        }
        if { !$XtraMode && $_set_or_wait_flag == 0} {
          set frmlen [expr [string length $orgFrame] / 2]
          if {$PortFrameArray($TxPort,NoOfStreams) > 256 && $inform_about_chkport} {
            htEcho $ht(chatty) "(fg)Note, 'chkport' must be informed about the changed stamp index."
            htEcho $ht(chatty) "(fg)Use ChkportOption(<port>, -frame-stamp-pos:42"
            set inform_about_chkport 0
          }
          if {$frmlen > 128 && $frameIndex >= 2} {
            global make_hw_native_limit_info
            if { [info exist make_hw_native_limit_info(128bytes)] == 1 && $make_hw_native_limit_info(128bytes) == 1} {
            } else {
              set make_hw_native_limit_info(128bytes) 1
            }
          }
        }
        if { !$frameIndex == 0 } {
          # The global SMB parameters can be in any stream, need to remember which
          if {[info exist PortFrameArray($TxPort,$frameIndex,signature)]} {
            set SMB_signature true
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

          if {[info exist PortFrameArray($TxPort,$frameIndex,load)]} {
            set SMB_framerate $frameIndex
            set totalload [expr  $PortFrameArray($TxPort,$frameIndex,load) + $totalload]
            if {$totalload > 100} {
              htEcho $ht(chatty)  "(fg)Hovsa! You are asking for more than 100% load ($totalload%) on SMB port $TxPort!"
              ExitNow
            }
          }
          if {[info exist PortFrameArray($TxPort,$frameIndex,framerate)]} {
            set SMB_framerate $frameIndex
          }
          #Load stream on STC
          if {$XtraMode} {
            LoadStream $TxPort $txFrame $frameIndex PortFrameArray $portIndex
          } else {
            LoadCustomStream $TxPort $txFrame $frameIndex PortFrameArray $portIndex 
          }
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
        }
        # Get the framecount for this port
#htEcho $ht(quiet) "Reached Here 1 : [array names PortFrameArray]"
#htEcho $ht(quiet) "Reached Here 4 : numFrames : $PortFrameArray($TxPort,$frameIndex,singleburst), frameCount :$frameCount"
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

      if ($foundframe) {
        # Only apply config if the frame is a real frame

        #########################   Check for Global parameters  ######################

        if { ![info exist numFrames($TxPort)] } {
          set numFrames($TxPort) $frameCount
        }
        set frameCount 0
        if {[info exist PortFrameArray($TxPort,[expr $frameIndex-1],G)]} {
          set interFrameGap [expr $PortFrameArray($TxPort,[expr $frameIndex-1],G)/8]
          htEcho $ht(debug)  "(fg)Configured $TxPort with $PortFrameArray($TxPort,[expr $frameIndex-1],G) bit gap"
        }

        # Check for random seed (if non is chosen, the default value is used
        if {$SMB_rndseed} {
          set randomSeed $PortFrameArray($TxPort,$SMB_rndseed,randomseed)
        }

        # Check for Singleburst / Multiburst
        if {$SMB_multiburst} {
          set burstSize $PortFrameArray($TxPort,$SMB_multiburst,FrmsPerBurst)
	  set duration $PortFrameArray($TxPort,$SMB_multiburst,NumberOfBurst)
#	  set burstGap $PortFrameArray($TxPort,$SMB_multiburst,InterBurstGap)
	  set totalCfgTx [expr [bigcalcRound $totalCfgTx + $PortFrameArray($TxPort,$SMB_multiburst,FrmsPerBurst)\
                                    * $PortFrameArray($TxPort,$SMB_multiburst,NumberOfBurst)]]
        } else {
	  set duration 1
	  set totalCfgTx [expr [bigcalcRound $totalCfgTx + $numFrames($TxPort)]]
          if {$firsttime} { 
              set burstSize $totalCfgTx 
          } else {
	      set burstSize $numFrames($TxPort)
          }
        }
        htEcho $ht(debug)  "(fg)Port $TxPort configured with $numFrames($TxPort) frames."

	# Change the oversize threshhold to support bigger frames.
	set oversize 10240

          # Check for trigger 1
	if {$XtraMode} {
          if {$SMB_trigger} {
            set hCapture [lindex $SBPort($TxPort) 6]
            set CaptureFilter [stc::get $hCapture -children-CaptureFilter]
	    if {[info exist portarray($TxPort,$SMB_trigger,signature)]} {
              htEcho $ht(chatty)  "(fg)Warning, signature also enables triggers!"
            }
	    set triglength [expr [string length $PortFrameArray($TxPort,$SMB_trigger,trigger1)] / 2];
            set trigpattern $PortFrameArray($TxPort,$SMB_trigger,trigger1)
            set trigoffset $PortFrameArray($TxPort,$SMB_trigger,trig1Offset)
            set dectrig ""
            set mask ""
            for {set x [expr $triglength-1]} {$x >= 0} {set x [expr $x-1]} {
              regexp ^(..)(.*) $trigpattern match strByte trigpattern
              set dec [expr 0x$strByte]
              lappend dectrig $dec
              lappend mask 255
            }
            # Check for trigger 2.  It will be and'ed or or'ed with trigger1
            if {![info exist PortFrameArray($TxPort,$SMB_trigger,trigger2)]} {
              set CaptureAnalyzerFilter(1) [stc::create "CaptureAnalyzerFilter" -under $CaptureFilter -IsSelected "TRUE" -FilterDescription {Trigger1} -Offset $trigoffset -Value $dectrig -Mask $mask -FrameConfig {<frame><config><pdus></pdus></config></frame>} ]

            } else { 
              set relation $PortFrameArray($TxPort,$SMB_trigger,depend)
              set relation [string toupper $relation]
              set CaptureAnalyzerFilter(1) [stc::create "CaptureAnalyzerFilter" -under $CaptureFilter -IsSelected "TRUE" -FilterDescription {Trigger1} -Offset $trigoffset -RelationToNextFilter $relation -Value $dectrig -Mask $mask -FrameConfig {<frame><config><pdus></pdus></config></frame>} ]
              
              set triglength [expr [string length $PortFrameArray($TxPort,$SMB_trigger,trigger2)] / 2];
              set trigpattern $PortFrameArray($TxPort,$SMB_trigger,trigger2)
              set trigoffset $PortFrameArray($TxPort,$SMB_trigger,trig2Offset)
              set dectrig ""
              set mask ""
              for {set x [expr $triglength-1]} {$x >= 0} {set x [expr $x-1]} {
                regexp ^(..)(.*) $trigpattern match strByte trigpattern
                set dec [expr 0x$strByte]
                lappend dectrig $dec
                lappend mask 255
              }
              
              set CaptureAnalyzerFilter(2) [stc::create "CaptureAnalyzerFilter" -under $CaptureFilter -IsSelected "TRUE" -FilterDescription {Trigger2} -Offset $trigoffset -Value $dectrig -Mask $mask -FrameConfig {<frame><config><pdus></pdus></config></frame>} ]
            }

          }
          
        }

        # Add card to Group
#htEcho $ht(quiet) "Tx Port : $TxPort, STC Ports List : $StcPorts"
        if { $numFrames($TxPort) > 0 } {
          set myTxPort [lindex $StcPorts [lsearch $DutPorts $TxPort]]
          lappend txgroup $myTxPort
          lappend duttxgroup $TxPort
	  set my_port($TxPort) $TxPort
        }
      } ;# end STC config frame
      ##################################   Done   ##############################
    }






    # Configure the analyzer ports and apply all configs
    ConfigAnalyzer SBPort

    set resultReturn [stc::apply]

    if {$firsttime} {
      foreach DutPort $DutPorts {
        set portIndex [lindex $SBPort($DutPort) 3]
        stc::perform ResultsClearAll -PortList $portIndex
      }
      set firsttime 0
    }

    # Check if to perform synchonization before transmission
    # This occur if a "Set" or "Wait" is the first commands in the PST file.
    if {$totalCfgTx == 0  && ![info exist syncPorts]} { break }
    if {$totalCfgTx != 0 } {
      after 2000

      # Start analyzer before traffic
      StartAnalyzer SBPort

      if {[info exist duttxgroup]} {
	   foreach myTxPort $duttxgroup {
             set DutPort $my_port($myTxPort)
       	     set portIndex [lindex $SBPort($DutPort) 3]
             if {!$XtraMode} {
               #Configure the Generator port for native mode
               set generator1 [stc::get $portIndex -children-Generator]
               lappend generatorList $generator1
               if { $streamIndex == 1 } {
                 set burstSize $streamIndex
               } else {
                 set burstSize [expr $streamIndex-1]
               }	
               stc::config $generator1 -Name "Generator 1"
               set generatorConfig1 [stc::get $generator1 -children-GeneratorConfig]
#               htEcho $ht(quiet) "Reached here.... generatorConfig1 is $generatorConfig1 burstSize is $burstSize"
               stc::config $generatorConfig1  -DurationMode "BURSTS" -BurstSize $burstSize -Duration 1
        } else {
          if { $burstSize == 0 } { set burstSize 1}
          # Initiate the generator port with the above settings for Xtra mode
          # Check for load
          set loadMode1 "PERCENT_LINE_RATE"
          set load1 10
          if {[info exist portarray($myTxPort,$frameIndex,load)]} {
            set load1 $portarray($myTxPort,$frameIndex,load)
          }

          if {[info exist portarray($myTxPort,$frameIndex,framerate)]} {
            set loadMode1 "FRAMES_PER_SECOND"
            set load1 $portarray($myTxPort,$frameIndex,framerate)
          }

          #Check for multiburst and set the load accordingly
          if {[info exist portarray($myTxPort,$frameIndex,InterBurstGap)]} {
            set loadMode1 "INTER_BURST_GAP"
            set load1 [expr $portarray($myTxPort,$frameIndex,InterBurstGap)/8]
          }

          set generator1 [stc::get $portIndex -children-Generator]
          lappend generatorList $generator1
          stc::config $generator1 -Name "Generator 1"
          set generatorConfig1 [stc::get $generator1 -children-GeneratorConfig]
          stc::config $generatorConfig1  -DurationMode "BURSTS" -BurstSize $burstSize -Duration $duration -LoadUnit $loadMode1 -FixedLoad $load1 -InterFrameGap $interFrameGap -OversizeFrameThreshold $oversize -RandomLengthSeed $randomSeed
        }
    }
      ##################### Start transmitting ..################################
#	htEcho $ht(quiet) "generatorList is $generatorList"
      stc::perform generatorStart -generatorList $generatorList
        htEcho $ht(quiet) "FG port(s):\[$txgroup\] transmitting.."
        unset txgroup
        unset duttxgroup
      }
      set teststart [exec date +%s]

      # Wait for the transmission to complete
#      stc::perform GeneratorStop -GeneratorList $generatorList
      stc::perform GeneratorWaitForStop -GeneratorList $generatorList
      #Give some time for analyzer to stop receiving traffic
      after 2000

      set teststop [exec date +%s]
      htEcho $ht(quiet) "([expr $teststop-$teststart-1] sec)"
      set totalCfgTx 0
      unset TxPortlist
      set generatorList ""
      stc::perform StreamBlockActivateCommand -Activate "FALSE" 

    }
    # Look for synchronization
    if { [info exist syncPorts] } {
      set TxPortlist [WaitSetSync syncPorts syncvectorlist]
      if {$TxPortlist == ""} {
        unset TxPortlist
      }
      # Is there anything more to do?
      if {![info exist PortFrameArray($TxPort,$frameIndex)] && ![info exist TxPortlist]  } { break }
    }

  } ;# end while

} ;# end proc TransmitPstFrames



proc LoadStream {txPort txFrame frameIndex PortFrameArray portIndex} {
  global ht preamble1

  upvar $PortFrameArray portarray

  #Set the default values for the variables
  set random_payload 0
  set random_frame 0
  set SMB_rndfrmsz 0
  set crc_error1 "FALSE"
  set signature1 "FALSE"
  set filltype1 "CONSTANT"
  set framemode1 "AUTO"
  set preamble1 "55555555555555d5"
  set loadMode1 "PERCENT_LINE_RATE"
  set load1 10

  set framelength [expr [string length $txFrame] / 2]
  regexp {^(..)(..)(..)(..)(..)(..)(..)(..)(..)(..)(..)(..)(.*)} $txFrame match d1 d2 d3 d4 d5 d6 s1 s2 s3 s4 s5 s6 restFrame
  set dest_mac "$d1:$d2:$d3:$d4:$d5:$d6"
  set src_mac "$s1:$s2:$s3:$s4:$s5:$s6"

  htEcho $ht(debug) "Creating STC stream for STC Port:$portIndex (Dut port:$txPort) Stream: $frameIndex, FS:$framelength"
  
  # Check for random framesize interval
  if {[info exist portarray($txPort,$frameIndex,randomframesize)]} {
    set SMB_rndfrmsz $frameIndex
    set random_frame 1
    set minFrameLength1 [expr $portarray($txPort,$SMB_rndfrmsz,MinRandomFs)]
    set maxFrameLength1 [expr $portarray($txPort,$SMB_rndfrmsz,MaxRandomFs)]
    set framemode1 "RANDOM"
  }

  # Set the Preamble Length
  if {[info exist portarray($txPort,[expr $frameIndex-1],PR)]} {
    set testPreamble [string tolower $portarray($txPort,[expr $frameIndex-1],PR)]
    if { $testPreamble != $preamble1} {
      set preamble1 $portarray($txPort,[expr $frameIndex-1],PR)
    }
  }

  # Check for CRC error injection
  if {[info exist portarray($txPort,$frameIndex,errorgeneration)]} {
    if { $portarray($txPort,$frameIndex,errorgeneration) == "crc" } {
      set crc_error1 "TRUE"
    }
  }

  # Check for signature
  if {[info exist portarray($txPort,$frameIndex,signature)]} {
    set signature1 "TRUE"
    # Check for random payload, it only works when signature is set.
    if {[info exist portarray($txPort,$frameIndex,payloadrandom)]} {
      set filltype1 "PRBS"
      set random_payload 1
    }
  }

  # Check for load
  if {[info exist portarray($txPort,$frameIndex,load)]} {
    set load1 $portarray($txPort,$frameIndex,load)
  }

  if {[info exist portarray($txPort,$frameIndex,framerate)]} {
    set loadMode1 "FRAMES_PER_SECOND"
    set load1 $portarray($txPort,$frameIndex,framerate)
  }

  #Check for multiburst and set the load accordingly
  if {[info exist portarray($txPort,$frameIndex,InterBurstGap)]} {
    set loadMode1 "INTER_BURST_GAP"
    set load1 [expr $portarray($txPort,$frameIndex,InterBurstGap)/8]
  }

  #Set the stream
#  htEcho $ht(quiet) "all the variables, random_frame : $random_frame, random_payload : $random_payload, portIndex:$portIndex, loadMode1:$loadMode1, load1:$load1, framemode1:$framemode1, signature1:$signature1, filltype1:$filltype1, src_mac:$src_mac, dest_mac:$dest_mac, preamble1:$preamble1, restFrame:$restFrame"

  if {$random_frame} {
    set streamBlock1 [stc::create StreamBlock -under $portIndex -EqualRxPortDistribution "FALSE" -LoadUnit $loadMode1 -Load $load1 -FrameLengthMode $framemode1 -frameconfig "" -InsertSig $signature1 -EnableFcsErrorInsertion $crc_error1 -FillType $filltype1 -AllowInvalidHeaders "TRUE" -MaxFrameLength $maxFrameLength1 -MinFrameLength $minFrameLength1 ]
#    set hEthernet [stc::create ethernet:EthernetII -under $streamBlock1 -name sb1_eth -srcMac $src_mac -dstMac $dest_mac -preamble $preamble1]

  } else {
    set streamBlock1 [stc::create StreamBlock -under $portIndex -EqualRxPortDistribution "FALSE" -LoadUnit $loadMode1 -Load $load1 -FrameLengthMode $framemode1 -frameconfig "" -EnableFcsErrorInsertion $crc_error1 -InsertSig $signature1 -FillType $filltype1 -AllowInvalidHeaders "TRUE"]
#    set hEthernet [stc::create ethernet:EthernetII -under $streamBlock1 -name sb1_eth -srcMac $src_mac -dstMac $dest_mac -preamble $preamble1]
  }

    if {!$random_payload} {
#      set Custom_1 [stc::create custom:Custom -under $streamBlock1 -pattern $restFrame]
      set txFrameTemp [string range $txFrame 0 [expr [string length $txFrame] - 9]]
      set Custom_1 [stc::create custom:Custom -under $streamBlock1 -Name "proto1" -pattern $txFrameTemp]
    } else {
      set hEthernet [stc::create ethernet:EthernetII -under $streamBlock1 -name sb1_eth -srcMac $src_mac -dstMac $dest_mac -preamble $preamble1]
    }

  # Check for vfd1
  if { [info exist portarray($txPort,$frameIndex,vfd1)] } {
    if { $portarray($txPort,$frameIndex,vfd1Mode) == "incr"} {
      set vfd1mode "INCR"
    } elseif {$portarray($txPort,$frameIndex,vfd1Mode) == "decr"} {
      set vfd1mode "DECR"
    } elseif {$portarray($txPort,$frameIndex,vfd1Mode) == "random"} {
      set vfd1mode "SHUFFLE"
    }

    set vfd1offset [expr $portarray($txPort,$frameIndex,vfd1Offset)/8]
    if {$portarray($txPort,$frameIndex,vfd1Length) <= 4} {
      set vfd1length $portarray($txPort,$frameIndex,vfd1Length)
    } else { set vfd1length 4 }
    set vfd1data ""
    set vfd1mask ""
    set vfd1step ""
    set nibbles [expr $portarray($txPort,$frameIndex,vfd1Offset)/4]
    regexp ^.{$nibbles}(.*) $txFrame match tempframe
    for {set x [expr $vfd1length-1]} {$x >= 0} {set x [expr $x-1]} {
      regexp ^(..)(.*) $tempframe match strByte tempframe
      append vfd1data $strByte
      append vfd1mask "FF"
      append vfd1step "00"
    }
    set vfd1step [string replace $vfd1step end end 1]

    if {[info exist portarray($txPort,$frameIndex,multiburst)]} {
      set vfd1count [expr $portarray($txPort,$frameIndex,FrmsPerBurst) * $portarray($txPort,$frameIndex,NumberOfBurst)]
    } else {
      set vfd1count $portarray($txPort,$frameIndex,singleburst)
    }

    set RangeModifier(1) [stc::create "RangeModifier" -under $streamBlock1 -Mask $vfd1mask -StepValue $vfd1step -RecycleCount $vfd1count -Offset $vfd1offset -ModifierMode $vfd1mode -DataType "BYTE" -Data $vfd1data -OffsetReference {proto1.pattern} -Name {vfd1} ]

  }

  # Check for vfd2
  if { [info exist portarray($txPort,$frameIndex,vfd2)] } {
    if { $portarray($txPort,$frameIndex,vfd2Mode) == "incr"} {
      set vfd2mode "INCR"
    } elseif {$portarray($txPort,$frameIndex,vfd2Mode) == "decr"} {
      set vfd2mode "DECR"
    } elseif {$portarray($txPort,$frameIndex,vfd2Mode) == "random"} {
      set vfd2mode "SHUFFLE"
    }

    set vfd2offset [expr $portarray($txPort,$frameIndex,vfd2Offset)/8]
    if {$portarray($txPort,$frameIndex,vfd2Length) <= 4} {
      set vfd2length $portarray($txPort,$frameIndex,vfd2Length)
    } else { set vfd2length 4 }
    set vfd2data ""
    set vfd2mask ""
    set vfd2step ""
    set nibbles [expr $portarray($txPort,$frameIndex,vfd2Offset)/4]
    regexp ^.{$nibbles}(.*) $txFrame match tempframe
    for {set x [expr $vfd2length-1]} {$x >= 0} {set x [expr $x-1]} {
      regexp ^(..)(.*) $tempframe match strByte tempframe
      append vfd2data $strByte
      append vfd2mask "FF"
      append vfd2step "00"
    }
    set vfd2step [string replace $vfd2step end end 1]

    if {[info exist portarray($txPort,$frameIndex,multiburst)]} {
      set vfd2count [expr $portarray($txPort,$frameIndex,FrmsPerBurst) * $portarray($txPort,$frameIndex,NumberOfBurst)]
    } else {
      set vfd2count $portarray($txPort,$frameIndex,singleburst)
    }

    set RangeModifier(2) [stc::create "RangeModifier" -under $streamBlock1 -Mask $vfd2mask -StepValue $vfd2step -RecycleCount $vfd2count -Offset $vfd2offset -ModifierMode $vfd2mode -DataType "BYTE" -Data $vfd2data -OffsetReference {proto1.pattern} -Name {vfd2} ]

  }

  # Apply the stream configurations.
  set resultReturn [stc::apply]

}


proc LoadCustomStream {txPort txFrame frameIndex PortFrameArray portIndex} {
  global ht
  upvar $PortFrameArray portarray
  set framelength [expr [string length $txFrame] / 2] 

  htEcho $ht(debug) "Creating STC stream for STC Port:$portIndex (Dut port:$txPort) Stream: $frameIndex, FS:$framelength"

  #STC supports max 1500 byte size of custom frame
  if {$framelength > 1500} {
    htEcho $ht(chatty) "Cannot create custom frame larger than 1500 bytes"
    ExitNow
  }

  #Configure the stream of custom frame on the transmitting port
#  htEcho $ht(chatty) "Reached Here.... portIndex is $portIndex txFrame is $txFrame"
#  set txFrameTemp [string range $txFrame 0 [expr [string length $txFrame] - 9]]
  set StreamBlock1 [stc::create StreamBlock -under $portIndex -EqualRxPortDistribution "FALSE" -FrameLengthMode "AUTO" -frameconfig "" -InsertSig "FALSE" -AllowInvalidHeaders "TRUE" ]
  set Custom_1 [stc::create custom:Custom -under $StreamBlock1 -pattern $txFrame]
}


proc GetStcCounters {DutPorts SBPort dumpToLog} {
  global StcPorts 

  upvar $SBPort _SBPort

  if {![info exist displayCaptureData]} {
    set displayCaptureData 1
  }

  set R0 20
  set R1 30
  set R2 40
  set R3 50
  set R4 60
  set R5 80
  set R6 100
  set R7 120
  set R8 140
  set R9 160
  set R10 180
  set R11 200
  set R12 220
  set R13 240
  set R14 260
  set R15 100000

  foreach DutPort $DutPorts {
    set card [lindex $_SBPort($DutPort) 1]
    set port [lindex $_SBPort($DutPort) 2]
    if { $dumpToLog } {
      set logfilename($DutPort) [CreateLogFile $DutPort $card $port]
      set logFileName $logfilename($DutPort)

      set fileid [open $logFileName a]
    } else {
      set fileid ""
    }

    set tx_handle [lindex $_SBPort($DutPort) 4]
    set rx_handle [lindex $_SBPort($DutPort) 5]
# Get the RX and TX statistics from STC
    set tx_counters [stc::get $tx_handle -resultHandleList]
    set rx_counters [stc::get $rx_handle -resultHandleList]
    array set rx_results [stc::get $rx_counters]
    array set tx_results [stc::get $tx_counters]

    puts $fileid "TxFrames=$tx_results(-TotalFrameCount)"
    puts $fileid "RxFrames=$rx_results(-TotalFrameCount)"
    puts $fileid "TxFrameRate=$tx_results(-GeneratorFrameRate)"
    puts $fileid "RxFrameRate=$rx_results(-TotalFrameRate)"
    puts $fileid "RxTrigRate=$rx_results(-ComboTriggerRate)"
    puts $fileid "RxByteRate=$rx_results(-TotalOctetRate)"
    puts $fileid "RxBytes=$rx_results(-TotalOctetCount)"
    puts $fileid "TxTrigger=0"
    puts $fileid "RxTrigger=$rx_results(-ComboTriggerCount)"
    puts $fileid "CRCerrors=$rx_results(-FcsErrorFrameCount)"
    puts $fileid "Oversize=$rx_results(-OversizeFrameCount)"
    puts $fileid "Undersize=$rx_results(-UndersizeFrameCount)"
    puts $fileid "Align=0,$rx_results(-FcsErrorFrameCount)"
    puts $fileid "Collision=0"
    puts $fileid "RxDataBitRate=$rx_results(-TotalBitRate)"
    puts $fileid "RxVlanFrames=$rx_results(-VlanFrameCount)"
    puts $fileid "RxJumboFrames=$rx_results(-JumboFrameCount)"
    puts $fileid "TxSignatureFrames=$tx_results(-GeneratorSigFrameCount)"
    puts $fileid "RxSignatureFrames=$rx_results(-SigFrameCount)"
    puts $fileid "Excessive collisions=0"
    puts $fileid "RxPauseFrames=$rx_results(-PauseFrameCount)"
    puts $fileid "DataIntegrityErrors=$rx_results(-FcsErrorFrameCount)"
    puts $fileid "IPChecksumErrors=$rx_results(-Ipv4ChecksumErrorCount)"
    puts $fileid "TxIPv4Frames=$tx_results(-TotalIpv4FrameCount)"
    puts $fileid "RxIPv4Frames=$rx_results(-Ipv4FrameCount)"

    if { $dumpToLog } {
      close $fileid
    }
  }

#  if { $displayCaptureData } {
#    GetCapturedFrames $DutPorts 1 0 _SBPort
#  }

}


proc ConfigAnalyzer { sbports } {
  global DutPorts ht analyzerCfg
  upvar $sbports SBPort

  foreach dutport $DutPorts {
    set portIndex [lindex $SBPort($dutport) 3]
    set analyzer_rx [stc::get $portIndex -children-Analyzer]
    stc::config $analyzer_rx -Name "Analyzer $dutport"
    set analyzerConfig_rx [stc::get $analyzer_rx -children-AnalyzerConfig]
    stc::config $analyzerConfig_rx -TimestampLatchMode "END_OF_FRAME" -OversizeFrameThreshold "10240" -Name "AnalyzerConfig $dutport"
    htEcho $ht(debug) "Configured the Analyzer port for $dutport"
  }
  set analyzerCfg 1

}


proc StartAnalyzer { sbports } {
  global DutPorts ht analyzerRunning analyzerList
  upvar $sbports SBPort

  set analyzerList ""
  foreach dutport $DutPorts {
    set portIndex [lindex $SBPort($dutport) 3]
    set analyzer_rx [stc::get $portIndex -children-Analyzer]
    lappend analyzerList $analyzer_rx
  }
  stc::perform analyzerStart -analyzerList $analyzerList
  htEcho $ht(debug) "Started Analyzer ports"
  set analyzerRunning 1

}


proc StartSBCapture { sbports } {
  global DutPorts
  upvar $sbports SBPort

  foreach dutport $DutPorts {
    set portIndex [lindex $SBPort($dutport) 3]
#    global ::portIndex
    set hCapture [lindex $SBPort($dutport) 6]
#    stc::config $hCapture -mode REGULAR_MODE -srcMode TX_RX_MODE
    stc::config $hCapture -mode REGULAR_MODE -srcMode TX_RX_MODE -SliceMode "ENABLE" -SliceOffset 8 -SliceCaptureSize 4000
    stc::apply
    stc::perform CaptureStart -captureProxyId $hCapture  
  }

}


proc StopSBCapture { sbports} {
  global DutPorts
  upvar $sbports SBPort

  foreach dutport $DutPorts {
    set hCapture [lindex $SBPort($dutport) 6]
    stc::perform CaptureStop -captureProxyId $hCapture
  }

}


proc GetCapturedFrames { DutPorts displayCaptureData dumpToLog SBPort} {
  upvar $SBPort _SBPort
  global ht preamble1

  foreach DutPort $DutPorts {
    set card [lindex $_SBPort($DutPort) 1]
    set port [lindex $_SBPort($DutPort) 2]
    set hCapture [lindex $_SBPort($DutPort) 6]
    set frameCount [stc::get $hCapture -PktCount]
    puts -nonewline "\nSBPort $_SBPort($DutPort) (DUT port $DutPort). Captured $frameCount frames. Logging: "

    # Create a portxx.log file
    if { $dumpToLog } {
      set logfilename($DutPort) [CreateLogFile $DutPort $card $port]
      set logFileName $logfilename($DutPort)
    }

    #get capture data
    for {set i 0} {$i < $frameCount} {incr i} {
      array set frameInfo [stc::perform CaptureGetFrameCommand -CaptureProxyId $hCapture -FrameIndex $i]
      if {$displayCaptureData} {
        htEcho $ht(chatty) ""
        htEcho $ht(chatty) "---------------------------------------------------------"
        htEcho $ht(chatty) "STC slot/port:$card/$port. DUT Port:$DutPort  Frame:[expr $i+1] Length:$frameInfo(-DataLength)"
        htEcho $ht(chatty) "---------------------------------------------------------"
      } else { puts -nonewline "." ;flush stdout}

      set capframe1 $frameInfo(-PacketData)
      ## Removing FCS from the captured frame
      set fcs [string length $capframe1]
      set capframe2 [string replace $capframe1 [expr $fcs-8] $fcs]
      set preamLen [expr [string length $preamble1] -1]
      set capframe [string replace $capframe2 0 $preamLen]
      #puts $capframe

      if { $dumpToLog } {
        # Add the captured frame to the 'portxx.log' file
        AddFrameToLog $logFileName $capframe
      }
      unset capframe
      unset frameInfo

    }
    unset frameCount
  }

}


proc CreateLogFile { portnr card port } {
  global SMBinfo

  set port_interface $SMBinfo(prefix,[expr $portnr])
  set portnr $SMBinfo(portnr,[expr $portnr])

  global portnr_converted
  if {[info exist portnr_converted]} {
    # Jaguar HACK
    if {$portnr==27||$portnr==28||$portnr==29||$portnr==30||$portnr==127||$portnr==128||$portnr==129||$portnr==130} {
      set portnr [expr $portnr + 2000]
    }
  }

  append logname $port_interface $portnr ".log"
  set fileid [open $logname w 0666]

  puts $fileid "# STC Card:$card Port:$port"
  close $fileid
  return $logname
}


proc d_stc { DutPorts SBPort } {
  global ht StcPorts

  upvar $SBPort _SBPort

  source port_setting.tcl
  foreach dutport $DutPorts {
    if {![info exist Setting($dutport,portSpeed)]} {
      htEcho $ht(chatty) "No port settings are specified for port $dutport, skipping its configuration...."
      continue
    }
    set portIndex [lindex $_SBPort($dutport) 3]
    set fc $Setting($dutport,fc)
    set dpx $Setting($dutport,dpx)
    set portSpeed $Setting($dutport,portSpeed)
    set autoneg $Setting($dutport,autoneg)

    # Set the port parameters
    if {[info exist StcPorts]} {
      htEcho $ht(chatty) "Configuring STC port [lindex $StcPorts [lsearch $DutPorts $dutport]] (dutport:$dutport) to $portSpeed/$dpx, FC:$fc (aneg:$autoneg)"
    } else {
      htEcho $ht(chatty) "Configuring STC port (dutport:$dutport) to $portSpeed/$dpx, FC:$fc (aneg:$autoneg)"
    }

    set etherHandle1 [stc::get $portIndex -activephy-Targets]
    if { !$autoneg } {
      stc::config $etherHandle1 -flowcontrol $fc -AutoNegotiation "FALSE" -Duplex $dpx -LineSpeed $portSpeed
    } else {
      stc::config $etherHandle1 -flowcontrol $fc -AutoNegotiation "TRUE"
      htEcho $ht(chatty) "Speed and Duplex mode can not be set when autonegotiation is on, so skipping settings."
    }
    set resultReturn [stc::apply]

  }

   htEcho $ht(chatty) "Done configuring speed/duplex/FC."
}


proc DisconnectStc { DutPorts SBPort } {
  global stcipaddress hProject

  upvar $SBPort _SBPort

  #Release the ports
  foreach DutPort $DutPorts {
    set card [lindex $_SBPort($DutPort) 1]
    set port [lindex $_SBPort($DutPort) 2]
    stc::release "$stcipaddress/$card/$port"
  }

  #Disconnect the chassis and delete the project
  stc::disconnect $stcipaddress
  stc::delete $hProject

}





