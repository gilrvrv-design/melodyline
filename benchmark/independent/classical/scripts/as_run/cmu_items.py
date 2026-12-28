from tests import *
def items():
    """The test files and then the CMU songs, these with the path of their file."""
    Y=pickle.load(open(OUT+'/cmu.pkl','rb'))[0]; F={os.path.basename(q)[:-4]:q.replace('\\','/') for q in glob.glob(ROOT+'/data/cmu/orig/test/*.mid')}
    for y in Y: y['mid']=F[y['name']]
    return pickle.load(open(OUT+'/tests2.pkl','rb'))+Y
