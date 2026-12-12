"""Decorative table lamp with scalloped copper-coloured shade. Dimensions in millimetres."""
import argparse
import numpy as np

from forms import lathe, skin, srgb, Model
from demo import eased


def make():
    def component(name, rings, rgb, rough, metallic):
        tint = np.vstack((rgb.reshape((-1,3)), rgb[0,0], rgb[-1,0]))
        lamp.add(name,skin(.001*rings), rough=rough, metal=metallic,tint=tint)

    lamp = Model()
    # Flat underside, rounded foot, recessed stripe, bent stem and high mounting collar.
    foot = [(24,2.4),(30,2.4),(31,2),(31.8,.5),(32.4,0),(39,0),(39.7,.3),(40,1.1),(40,2.1),(40.5,2.5),(42.7,2.5),(43.7,2.9),(44.5,3.8),(44.5,4.6),(44,5.1),(43.4,5.2),(43.4,5.6),(44,5.7),(44.5,6.2),(44.5,7.5),(44,8.5)]
    # height and centre displacement vary separately from the diameter.
    trunk = eased([(43.3,9.3,0),(39,12,0),(32,15.2,0),(24,18.3,-.25),(18,21.8,-1.2),(14,26.2,-2.5),(11,32,-4),(9.7,40,-5.5),(8.2,50,-5.5),(7.5,60,-2),(7.1,70,4.5),(7.0,80,13.3),(7.1,90,20.6),(7.1,99,24.3),(7.2,108,25.9),(7.6,117,26),(8.9,122,26),(10.8,125,26)],5)
    mount = [(11.8,126),(12.3,126.6),(12.6,127.6),(12.6,129),(12.4,129.3),(12.1,129.5),(12.1,129.9),(12.4,130.1),(12.6,130.5),(12.6,135),(12.3,136),(11.8,136.7),(11.2,137),(11.2,139.5),(11,140),(8,140)]
    profile = np.vstack((foot,trunk[:,:2],mount))
    stem = lathe(profile,96)
    xoff = np.r_[np.zeros(len(foot)),trunk[:,2],np.full(len(mount),26)]
    phase = np.arange(96)*(2*np.pi/96)
    z = stem[:,:,1]
    relief = (np.cos(12*phase-.024*z)+1)*.52*np.sin(np.pi*np.clip((z-9.3)/52,0,1))**1.5
    stem[:,:,0]+=relief*np.cos(phase)+xoff[:,None]
    stem[:,:,2]-=relief*np.sin(phase)
    rgb = np.ones_like(stem)*srgb('18585a')
    rgb[:9]=srgb('103735')
    rgb[11:16]=srgb('dcad6d')
    rgb[-len(mount):]=srgb('c28a49')
    rgb[len(foot)+len(trunk)+4:len(foot)+len(trunk)+7]=srgb('604634')
    component('Stem',stem,rgb,.29,0.)
    # Underside forms a shallow, opaque diffuser. The canopy lip is rolled over its perimeter.
    lower = [(8,138),(13,138),(14,137.8),(15,137.3),(16,136),(18,133),(24,129),(34,125),(44,122.5),(54,121),(61,120.8),(65,120.8),(68,120),(69,119),(70,117),(71,116),(72.5,115.5),(74,115.5),(75.3,116),(76,117.1),(76,118.3),(75.6,119.5),(74.8,120.1)]
    dome = eased([(74,121),(71,127),(65,137),(58,147),(50,156),(42,163),(33,168),(24,171.5),(16,173),(10.5,173.3)],6)
    tip = [(9.7,173.5),(9,174),(8.4,175),(8.4,175.8),(8,176.4),(7,176.6),(6.6,177),(6.4,178.5),(6,179.6),(5,180.8),(3.8,181.6),(2,182),(1,182.1)]
    profile = np.vstack((lower,dome,tip))
    shade = lathe(profile,192)
    r = profile[:,0,None]
    theta = np.arange(192)*(2*np.pi/192)
    wave = np.cos(12*theta+.17)
    petal = ((wave+1)/2)**2
    w = np.maximum(0,(r-16)/60)**1.55
    shade[:,:,0]+=26 + np.cos(theta)*w*(petal*5-1.6)
    shade[:,:,2]-=np.sin(theta)*w*(petal*5-1.6)
    shade[:,:,1]-=w*wave*2.7
    pigment = .92 + .065*petal + .012*np.sin(4*theta)
    rgba = np.ones_like(shade)*srgb('be411c')*pigment[...,None]
    rgba[:15]=srgb('f6e2b9')
    rgba[15:22]=srgb('db9d55')
    rgba[-len(tip):]=srgb('d59d5c')
    component('Canopy',shade,rgba,.26,0.)
    return lamp


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Собрать настольную лампу с изогнутой ножкой и волнистым краем плафона")
    cli.add_argument("out")
    make().save(cli.parse_args().out)
