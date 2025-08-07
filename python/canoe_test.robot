*** Settings ***
Library             canoelibrary.py

***Test Cases ***
canoe set up
    open canoe
    can start measurement
    sleep   1s
    can stop measurement


check bus status
    open canoe
    can start measurement
    sleep   2s
    can get can bus statistics
    can stop measurement

check bus signal
    open canoe
    can start measurement
    can get bus nodes info
    sleep   1s
    can set signal value        CAN      2      Vehical_status     Horn_button       true        1
    can get signal value        CAN      2      Vehical_status     Horn_button       true        
    ${value}=    can get signal value     CAN     2       Vehical_status1     Horn_button     false       
    log         raw val is: ${value}
    sleep   1s
    can stop measurement

check sys variable
    open canoe
    can start measurement
    sleep       2s
    can set system variable value       sys_var_demo::Horn_button       1        
    ${val}=    can get system Variable value    sys_var_demo::Horn_button
    Log    system variable value:  ${val}
    Should Be Equal As Integers    ${val}       1
    can stop measurement
