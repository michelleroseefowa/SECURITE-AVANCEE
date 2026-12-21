# ~/ot/detect-modbus.zeek - SONDE-OT
# Signale toute écriture Modbus venant d'une autre source que la station d'ingénierie.
# Le script ne bloque rien : il compare et émet une notice.

@load base/protocols/modbus

module OTWatch;

export {
    redef enum Notice::Type += { Modbus_Ecriture_Non_Autorisee };
}

const stations_autorisees: set[addr] = { 10.20.81.10 } &redef;
const codes_ecriture: set[count] = { 5, 6, 15, 16, 22, 23 };

event modbus_message(c: connection, headers: ModbusHeaders, is_orig: bool)
{
    if ( is_orig && headers$function_code in codes_ecriture
         && c$id$orig_h !in stations_autorisees )
        NOTICE([$note=Modbus_Ecriture_Non_Autorisee, $conn=c,
                $msg=fmt("Ecriture Modbus (code %d) depuis %s vers %s",
                         headers$function_code, c$id$orig_h, c$id$resp_h)]);
}
