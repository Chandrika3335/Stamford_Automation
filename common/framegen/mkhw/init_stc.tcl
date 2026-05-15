

###################### STC initilization #########################
set temp "/import/desapps/tcl/bin/tclsh $auto_path"
puts $auto_path
set skip_config 1
set 10G_Port 0
set SMB_copper 1
set auto_path "$temp /usr/share/tcl8.4 /usr/share/tcl8.5"

if {[catch {package require SpirentTestCenter}]} {
  if {$env(EXB_SITE) == "Austin"} {
  #set auto_path "$temp /group/val/STC/STC_450/Spirent_TestCenter_4.50/Spirent_TestCenter_Application_Linux"
  set auto_path "$temp /group/val/STC/STC_4p62/Spirent_TestCenter_Auto_Linux_4.62/Spirent_TestCenter_4.62/Spirent_TestCenter_Application_Linux"
  } else {
  htEcho $ht(debug) "Entered loop for servalt STC as required package was not found"
  htEcho $ht(debug) "The value of project name is $env(EXB_DESIGN_NAME)"
  set auto_path "$temp /users/vdeep/spirent/Spirent_TestCenter_4.71/Spirent_TestCenter_Application_Linux/"
  }
}
package require SpirentTestCenter

set DutPortsTmp $DutPorts
if {[info exists Num_Duts]} {
  for {set i 2} {$i <= $Num_Duts} {incr i} {
    if {[info exists DutPorts_[set i]]} {
      foreach p [set DutPorts_$i] {
        lappend DutPortsTmp $p
      }
    }
  }
} else {
  if {[info exists DutPorts_2]} {
    foreach p $DutPorts_2 {
      lappend DutPortsTmp $p
    }
  }
  if {[info exists DutPorts_3]} {
    foreach p $DutPorts_3 {
      lappend DutPortsTmp $p
    }
  }
  if {[info exists DutPorts_4]} {
    foreach p $DutPorts_4 {
      lappend DutPortsTmp $p
    }
  }
}

foreach p $DutPortsTmp {
    set i 0
    foreach a $DutPortsTmp {
        if {$p == $a} {
            incr i
        }
    }
    if {$i > 1} {
        puts "Error. You can't have duplicate DUT port numbers."
    }
}

if {[info exist skip_config]} {
  if {[info exists stcipaddress] && [info exist dutaddress] } {
    htEcho $ht(chatty) "STC:$stcipaddress, ports:{$StcPorts} --> DUT:$dutaddress, ports:{$DutPortsTmp}"
  } elseif {[info exists stcipaddress] } {
    htEcho $ht(chatty) "STC:$stcipaddress, ports:{$StcPorts} --> ? (no DUT Defined)"
  } elseif {[info exist dutaddress]} {
    htEcho $ht(chatty) "DUT address:$dutaddress, ports:{$DutPortsTmp} (no STC defined)"
  }
}

  # Create a project
set hProject [stc::create project]

#if {![info exist skip_config]} {
  # Connect to the STC 
  stc::connect $stcipaddress

  # Get the handle to the physical chassis
  set chassisHandle [stc::get system1 -children-PhysicalChassisManager]
  set mgrHandle [stc::get $chassisHandle -children-PhysicalChassis]
  set mgrHandleList [stc::get $chassisHandle -children-PhysicalChassis]

  # Map the defined STC ports to the physical STC ports
  set modHandleList [stc::get $mgrHandle \
             -children-PhysicalTestModule]
  foreach modHandle $modHandleList {
    array set mEntry [stc::get $modHandle ]
    if { $mEntry(-Status) == "MODULE_STATUS_UNKNOWN" } {
      for {set a 1} {$a<3} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
      }
    } else {
      if { [regexp -nocase "8-PORT" $mEntry(-Description)] } {
        for {set a 1} {$a<9} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
        }
      } elseif { [regexp "10G SFP" $mEntry(-Description)] } {
        for {set a 1} {$a<3} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
        }
      } elseif { [regexp "12 PORT" $mEntry(-Description)] } {
        for {set a 1} {$a<13} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
        }
      } elseif { [regexp "12-PORT" $mEntry(-Description)] } {
        for {set a 1} {$a<13} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
        }
      } elseif { [regexp "16-PORT" $mEntry(-Description)] } {
        for {set a 1} {$a<17} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
        }
      } elseif { [regexp "CM-1G-D12" $mEntry(-Model)] } {
        for {set a 1} {$a<13} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
        }
      } elseif { [regexp "FX2-40G-Q5" $mEntry(-Model)] } {
        for {set a 1} {$a<21} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
        }

      } else {
        for {set a 1} {$a<5} {incr a} {
          lappend cardlist [list $mEntry(-Index) $a]
        }
      }
    }
  }
#}

### Need to do some enhancements here
#foreach mgrHandle $mgrHandleList {
#set modHandleList [stc::get $mgrHandle \
#-children-PhysicalTestModule]
#foreach modHandle $modHandleList {
#array set mEntry [stc::get $modHandle ]
#puts "Card($mEntry(-Index)) $mEntry(-ProductId):$mEntry(-SerialNum):
#$mEntry(-FirmwareVersion):$mEntry(-Status):$mEntry(-Description)"
#set pgroupList [stc::get $modHandle -children-physicalportgroup]
#puts "-------$pgroupList\n"
#   foreach pg $pgroupList {
#puts "here in getting user.............\n"
#   array set pgEntry [stc::get $pg]
#   puts "\t$pgEntry(-Name) $pgEntry(-OwnershipState) $pgEntry(-Status) Reserved:(-ReservedByUser) $pgEntry(-OwnerUserId) $pgEntry(-OwnerHostname)"
#   set portList [stc::get $pg -children-physicalport]
#   foreach ptEntry $portList {
#   array set pEntry [stc::get $ptEntry]
#   puts "\t\t$pEntry(-Name) $pEntry(-Location)"
#   }
#}
#}
#}
  htEcho $ht(debug) "The value of cardlist is $cardlist"
  set i 0
  foreach port $StcPorts {
    set dutport [lindex $DutPortsTmp $i]
    lappend tmpList $dutport
    set SBPort($dutport) [list 0 [lindex [lindex $cardlist $port] 0] [lindex [lindex $cardlist $port] 1]]
    htEcho $ht(debug) "The value of SBPort($dutport) = $SBPort($dutport)"
    incr i
  }

if {[info exist skip_config]} {
   # Create the ports
  foreach dutport $DutPortsTmp {
    set slot [lindex $SBPort($dutport) 1]
    set port [lindex $SBPort($dutport) 2]
    set hPort [stc::create port -under $hProject -location //$stcipaddress/$slot/$port -useDefaultHost False ]
    lappend SBPort($dutport) $hPort
    puts "$SBPort($dutport)\n"
   # Initialize the ports
   if {$10G_Port} {
     set fiberPort [stc::create Ethernet10GigFiber -under $hPort ]
   } else {
   # Change the port type to copper
      if {$SMB_copper} {
        set copperPort [stc::create EthernetCopper  -under $hPort ]
        stc::perform PortSetupSetActivePhy -activephy $copperPort
      } else {
        set fiberPort [stc::create EthernetFiber  -under $hPort ]
        stc::perform PortSetupSetActivePhy -activephy $fiberPort
      }
    }

   # Subscribe for results
    set tx_result [stc::subscribe -parent $hProject -resultParent $hPort -configType generator -resultType generatorPortResults ]
    lappend SBPort($dutport) $tx_result
    set rx_result [stc::subscribe -parent $hProject -resultParent $hPort -configType analyzer -resultType analyzerPortResults ]
    lappend SBPort($dutport) $rx_result
    set hCapture [stc::get $::hPort -children-capture]
#    stc::config $hCapture -SliceMode "ENABLE" -SliceOffset 8
    lappend SBPort($dutport) $hCapture
  }
}
   
if {[info exist skip_config]} {
   # Reserve the physical ports
  foreach dutport $DutPortsTmp {
    set slot [lindex $SBPort($dutport) 1]
    set port [lindex $SBPort($dutport) 2]
    #stc:::reserve //$stcipaddress/$slot/$port 
    if {$env(EXB_DESIGN_NAME) == "servalt"} {
      if {[info exist DontReservePorts]} {
        #set ht(debug) 1
        htEcho $ht(debug) "Not Reserving port and going ahead"
      } else {
        stc::perform ReservePort -Location //$stcipaddress/$slot/$port
      }
    } else {
        stc::perform ReservePort -Location //$stcipaddress/$slot/$port -RevokeOwner "TRUE"
    }
    #stc::perform ReservePort -Location //$stcipaddress/$slot/$port
  }
# Create the mapping between physical and logical ports and apply config
}

set i 0
  foreach port $StcPorts {
    set dutport [lindex $DutPortsTmp $i]
    htEcho $ht(debug) "The value of SBPort($dutport) = $SBPort($dutport)"
    incr i
  }
stc::perform SetupPortMappings
stc::apply



