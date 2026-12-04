import radio
from microbit import *
import uasyncio
SENDER_ID = 1
csv = open("log.csv","a")
csv.write("NEW ENTRY\n")
csv.write("timestamp,message,hops,senderid,status\n")
radio.on()
radio.config(length=64, queue = 10, channel = 42, power = 6, group = 42, data_rate = radio.RATE_1MBIT)
#packet format: message,num of hops so far, id of sender
def send_packet(message,senderid,hops=0):
    packet = f"{message},{hops},{senderid}"
    radio.send(packet)
def receive_packet(packet):
    if packet != None:
        fields = packet.split(",")
        if len(fields) == 3:
            return fields[0],fields[1],fields[2]
def rebroadcast(packet,maxhops=3):
    fields = packet.split(",")
    newpacket = ""
    if not int(fields[1]) >= maxhops:
        fields[1] = int(fields[1]) + 1
        newpacket = f"{fields[0]},{fields[1]},{fields[2]}"
        radio.send(newpacket)
        return newpacket

#uasyncio funcs
async def receiver():
    while True:
        packet = radio.receive()
        received_packet = receive_packet(packet)
        
        if received_packet != None:
            received_packet_string = f"{received_packet[0]},{received_packet[1]},{received_packet[2]}"
            print(received_packet)
            timestamp = running_time()
            csv.write(f"{timestamp},{received_packet[0]},{received_packet[1]},{received_packet[2]},packet received\n")
            csv.flush()
            
            
            sent_packet = rebroadcast(received_packet_string)
            timestamp = running_time()
            if not sent_packet == None:
                csv.write(f"{timestamp},{sent_packet},packet rebroadcasted\n")
                csv.flush()
            else:
                csv.write(f"{timestamp},{received_packet[0]},{received_packet[1]}(hop limit),{received_packet[2]},packet not rebroadcasted(hop limit)\n")
                csv.flush()
        await uasyncio.sleep_ms(10)
async def buttons():
    while True:    
        if button_a.was_pressed():
            send_packet("A", SENDER_ID)
            timestamp = running_time()
            csv.write(f"{timestamp},A,0,{SENDER_ID},packet sent\n")
            csv.flush()
        if button_b.was_pressed():
            send_packet("B", SENDER_ID)
            timestamp = running_time()
            csv.write(f"{timestamp},B,0,{SENDER_ID},packet sent\n")
            csv.flush()
        await uasyncio.sleep_ms(10)
#mainloop
async def main():
    uasyncio.create_task(receiver())
    uasyncio.create_task(buttons())
    while True:
        await uasyncio.sleep_ms(1000)
uasyncio.run(main())
