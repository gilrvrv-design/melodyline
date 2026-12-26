"""A pytest plugin: melodyline's tests run the model named by SPEC (mix, or an .npz)."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))  # training/
from work import CODE,DUET,SRC,WORK
import os,sys
sys.path[:0]=[WORK+'/moe']
import moemix; moemix.use(os.environ.get('SPEC','mix'))
