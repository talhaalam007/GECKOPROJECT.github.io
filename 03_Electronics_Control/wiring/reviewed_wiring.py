"""Render the reviewed target wiring. This is a proposed revision, not as-built evidence."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
from matplotlib.backends.backend_pdf import PdfPages
HERE=Path(__file__).resolve().parent;FIG=HERE.parents[1]/'assets/fig'
FIG.mkdir(parents=True,exist_ok=True)
def main():
    fig,ax=plt.subplots(figsize=(10,4.4));ax.set(xlim=(0,100),ylim=(0,45));ax.axis('off')
    def box(x,y,w,h,text):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.4',fc='#edf4f2',ec='#176b60'));ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=10)
    def line(pts,col='#bd4d3c'):
        ax.plot(*zip(*pts),color=col,lw=2)
    box(1,24,15,13,'2S pack\n7.4 V nominal\n8.4 V full')
    box(24,27,17,10,'INA219\nVIN+ → VIN−\n0.1 Ω shunt')
    box(53,27,20,10,'XL4015\nservo regulator')
    box(83,27,16,10,'9 servo\npower leads')
    box(50,6,26,13,'L7805 → nominal 5 V\nUSB VBUS + sonar*\nCin 0.33 / Cout 0.1 µF')
    box(84,6,15,13,'ESP32\nUSB VBUS')
    line([(16,33),(20,33),(24,33)]);ax.text(20,39,'Switch',ha='center',fontsize=9)
    line([(41,33),(53,33)]);line([(47,33),(47,13),(50,13)]);line([(73,33),(83,33)]);line([(76,13),(84,13)])
    line([(9,24),(9,2),(92,2),(92,6)],'#243c55');line([(63,27),(63,23),(80,23),(80,2)],'#243c55');line([(90,27),(90,23),(80,23)],'#243c55');line([(63,6),(63,2)],'#243c55');line([(33,27),(33,2)],'#243c55')
    ax.text(31,0,'Common ground · dedicated servo current path',fontsize=10,color='#243c55')
    ax.text(77,40,'Servo rail: 6 V proposed; SG90 rating unresolved',ha='center',fontsize=9,color='#9d4d25')
    ax.text(45,21,'Both branches monitored',fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG/'power.png',dpi=180,bbox_inches='tight');fig.savefig(FIG/'power.svg',bbox_inches='tight')
    with PdfPages(HERE/'GeckoBot_Reviewed_Wiring.pdf') as pdf:
        fig.suptitle('Target power topology · requires loaded-voltage and current-path checks',fontsize=12);pdf.savefig(fig,bbox_inches='tight');plt.close(fig)
        fig,ax=plt.subplots(figsize=(10,6));ax.axis('off')
        pins=[['FL shoulder / elbow','13 / 14'],['FR shoulder / elbow','16 / 17'],['RL shoulder / elbow','18 / 19'],['RR shoulder / elbow','23 / 27'],['Tail','32'],['SDA / SCL (MPU6050 + INA219)','21 / 22'],['Ultrasonic TRIG / ECHO','25 / 26'],['On-board LED','2'],['Relay disabled','4 reserved']]
        ax.set_title('GPIO connections · classic ESP-WROOM-32 DevKit',fontsize=15,pad=16)
        tb=ax.table(cellText=pins,colLabels=['Signal','GPIO'],colWidths=[.65,.25],loc='upper center',cellLoc='left');tb.auto_set_font_size(False);tb.set_fontsize(11);tb.scale(1,1.9)
        ax.text(.05,.13,'MPU6050 + INA219: logic supply 3.3 V; common GND; I²C addresses 0x68 and 0x40.\n*Proposed standard HC-SR04: VCC 5 V, GND common, TRIG GPIO25.\nECHO → 10 kΩ → GPIO26 node → 15 kΩ → GND (5 V echo becomes about 3 V).',fontsize=11,transform=ax.transAxes,linespacing=1.7)
        ax.text(.05,.015,'PWM OFF / E-STOP detaches signals. It does not disconnect the battery.\nThe original 3.3 V sonar arrangement and final rewire require module-specific verification.',fontsize=10,transform=ax.transAxes)
        pdf.savefig(fig,bbox_inches='tight');fig.savefig(FIG/'pins.png',dpi=180,bbox_inches='tight');plt.close(fig)
if __name__=='__main__':main()
