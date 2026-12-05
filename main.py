import radio
from microbit import *
SENDER_ID = 1
csv = open("log.csv","w")
csv.write("NEW ENTRY\n")
csv.write("timestamp,message,hops,senderid,status\n")
radio.on()
radio.config(length=64, queue = 10, channel = 42, power = 7, group = 42, data_rate = radio.RATE_1MBIT)
#packet format: message,num of hops so far, id of sender
def send_packet(message,senderid,hops=0):
    packet = "{},{},{}".format(message,hops,senderid)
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
        newpacket = "{},{},{}".format(fields[0],fields[1],fields[2])
        radio.send(newpacket)
        return newpacket

#asyncio funcs
def receiver():
    
    packet = radio.receive()
    received_packet = receive_packet(packet)
    
    if received_packet != None:
        received_packet_string = "{},{},{}".format(received_packet[0],received_packet[1],received_packet[2])
        print(received_packet)
        timestamp = running_time()
        csv.write("{},{},{},{},packet received\n".format(timestamp,received_packet[0],received_packet[1],received_packet[2]))
        
        
        
        sent_packet = rebroadcast(received_packet_string)
        timestamp = running_time()
        if not sent_packet == None:
            csv.write("{},{},packet rebroadcasted\n".format(timestamp,sent_packet))
            
        else:
            csv.write("{},{},{},packet not rebroadcasted(hop limit)\n".format(timestamp,received_packet[0],received_packet[1] + "(hop limit)",received_packet[2]))
            
def buttons():
        
    if button_a.was_pressed():
        send_packet("A", SENDER_ID)
        timestamp = running_time()
        csv.write("{},A,0,{},packet sent\n".format(timestamp,SENDER_ID))
        
    if button_b.was_pressed():
        send_packet("B", SENDER_ID)
        timestamp = running_time()
        csv.write("{},B,0,{},packet sent\n".format(timestamp,SENDER_ID))
        
        
#mainloop
while True:
    receiver()
    buttons()
    sleep(10)
