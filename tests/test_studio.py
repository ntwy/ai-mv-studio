"""End-to-end checks using generated music, including failure cases.
Run via python -m unittest discover -s tests -v from a checkout.
"""
from __future__ import annotations
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import subprocess as sp
import sys
import unittest
import wave

import numpy as np

SCRIPTS=Path(__file__).resolve().parents[1]/'skills'/'direct-music-video'/'scripts'
sys.path.insert(0,str(SCRIPTS))
import example
import mv
import review
import score


def wav(path,x):
    with wave.open(str(path),"wb")as w:
        w.setparams((2,2,48000,0,"NONE","no compression"))
        w.writeframes(np.asarray(x,dtype="<i2").tobytes())


def run(*parts,expect=0):
    r=sp.run([sys.executable,"-X","utf8","-B",str(SCRIPTS/"mv.py"),*map(str,parts)],
             capture_output=True,text=True,encoding="utf8")
    if (r.returncode==0)!=(expect==0) or (expect and "Traceback" in r.stderr):
        raise AssertionError(str(parts)+"\n"+r.stderr+r.stdout)
    return r.stdout if not expect else r.stderr


class Clock(unittest.TestCase):
    def test_fractional_timing(self):
        for rate in [24,25,30,60,"24000/1001","30000/1001","60000/1001"]:
            fps=score.fps_value(rate)
            for f in [0,1,2,59,510,719,10000,240000]:
                s=score.to_sample(f,fps)
                self.assertEqual(score.to_frame(s,fps),f)
                self.assertLessEqual(abs(Fraction(f*48000)/fps-s),.5)
            self.assertEqual(score.duration_frames(48000,fps),-(-fps.numerator//fps.denominator))
        self.assertEqual(score.to_frame(400,60),1)
        self.assertEqual(score.to_frame(399,60),0)
        self.assertEqual(score.duration_frames(801,60),2)
        self.assertEqual(score.to_sample(60,"60000/1001"),48048)
        with self.assertRaises(ValueError):
            score.fps_value("120")

    def test_silence_and_short_files(self):
        with TemporaryDirectory()as d:
            folder=Path(d)
            audio=folder/"silence.wav"
            for n in (12000,20000,5*48000):
                wav(audio,np.zeros((n,2),dtype="i2"))
                result,events=score.analyse(audio,folder,60)
                self.assertEqual(events,[])
                self.assertEqual(result["grid"]["basis"],"unresolved")
                self.assertEqual(result["section_starts"],[0])
            result,events=score.analyse(audio,folder,60,bpm=120,first_beat=.25)
            self.assertEqual([r["frame"] for r in events],list(range(15,300,30)))
            wav(audio,np.zeros((11999,2),dtype="i2"))
            with self.assertRaises(ValueError):
                score.analyse(audio,folder,60)

    def test_antiphase(self):
        x=np.zeros(48000*9,dtype="i2")
        for s in range(12000,len(x)-640,24000):
            x[s:s+640]=(np.sin(np.arange(640)*.16)*18200).astype("i2")
        _,_,_,hits=score.features(np.column_stack((x,-x)))
        self.assertGreaterEqual(len(hits),17)
        self.assertTrue(all(abs(f%50-25)<=1 for f in hits))

    def test_lrc_preserves_multiple_lines(self):
        with TemporaryDirectory()as d:
            lrc=Path(d)/"x.lrc"
            lrc.write_text("[offset:+20]\n[00:00.23][00:02.23]潮\n[00:00.23]Two\n[99:10]end\n","utf8")
            cues=score.read_lrc(lrc,Fraction(60),600)
            self.assertEqual(cues,[{"frame":15,"text":"潮"},{"frame":15,"text":"Two"},{"frame":135,"text":"潮"}])
            lrc.write_text("[00:75]bad","utf8")
            with self.assertRaises(ValueError):
                score.read_lrc(lrc,Fraction(60),600)

    def test_two_rates_and_rest(self):
        with TemporaryDirectory()as d:
            root=Path(d)
            (root/"Audio").mkdir()
            audio=root/"Audio"/"Mix.wav"
            example.compose(audio)
            result,events=score.analyse(audio,root,60)
            observed=[x['frame']for x in events if x['event']=='beat']
            self.assertEqual(result['grid']['basis'],'local attacks')
            self.assertAlmostEqual(result['grid']['local'][0]['bpm'],120,delta=1)
            self.assertAlmostEqual(result['grid']['local'][-1]['bpm'],96,delta=1)
            self.assertFalse(any(abs(f-255)<5 for f in observed))
            expect=[round(t*60)for t in example.beats()]
            self.assertTrue(all(min(abs(f-k)for f in observed)<=1 for k in expect))

    def test_quiet_neighboring_a_loud_attack(self):
        # A dot product alone can be dominated by later louder sounds. Both
        # direction and sign of the delay matter when checking a trimmed export.
        rng=np.random.default_rng(991)
        a=np.round(rng.normal(size=(48000*6,2))*450).astype("i2")
        a[-4800:]*=12
        b=np.zeros_like(a)
        for k in [-4800,0,4800]:
            b[:]=0
            if k<0:b[:k]=a[-k:]
            else:b[k:]=a[:len(a)-k]
            matches=review.test_audio(a,b)
            self.assertEqual(len(matches),3)
            self.assertEqual({r['lag_samples']for r in matches},{k})

class Assembly(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/"试片 with spaces"
        run("demo",self.root)
    def edit(self):
        return score.read_table(self.root/"shots.csv")
    def apply(self,rows):
        score.table(self.root/"shots.csv",rows,mv.COLUMNS)
    def board_export(self):
        run("board",self.root)
        html=(self.root/"Board.html").read_text("utf8")
        self.assertNotIn(str(self.root),html)
        data=json.loads(html.split("const data=",1)[1].split(";\n",1)[0])
        self.assertEqual(len(data["peaks"]),600)
        self.assertEqual(data["media"],"Audio/Mix.wav")
        return {k:data[k]for k in ["source","edit","shots","schema"]}

    def test_local_board_roundtrip(self):
        self.apply([dict(z,reason="</script><script>bad()</script>")for z in self.edit()])
        initial=(self.root/"shots.csv").read_bytes()
        patch=self.board_export()
        self.assertNotIn("bad()</script>",(self.root/"Board.html").read_text("utf8"))
        run("board",self.root,expect=1)
        patch["shots"][0]["action"]="转向日出，f15"
        patch["shots"][0]["accent"]=16
        export=self.root/"Board.edit.json"
        score.write_json(export,patch)
        run("apply",self.root,export)
        self.assertEqual(self.edit()[0]["action"],"转向日出，f15")
        self.assertEqual(self.edit()[1]["plate"],"Pass/Tide.mov")
        self.assertEqual(self.edit()[0]["accent"],"16")
        self.assertEqual(next((self.root/"Versions").glob("*.csv")).read_bytes(),initial)
        self.assertIn("changed since",run("apply",self.root,export,expect=1))
        run("check",self.root)
        run("build",self.root)

    def test_board_locks(self):
        initial=(self.root/"shots.csv").read_bytes()
        patch=self.board_export()
        p=self.root/"Board.edit.json"
        for field,value in [("source_frame",-1),("end",0),("accent",True),("unknown",1),("plate","../Other.mp4")]:
            mod=json.loads(json.dumps(patch))
            mod["shots"][1][field]=value
            score.write_json(p,mod)
            run("apply",self.root,p,expect=1)
        patch["source"]="other"
        score.write_json(p,patch)
        self.assertIn("another soundtrack",run("apply",self.root,p,expect=1))
        self.assertEqual((self.root/"shots.csv").read_bytes(),initial)
        self.assertFalse(list((self.root/"Versions").iterdir()))
        outside=Path(self.temp.name)/"Outside.mp4"
        outside.touch()
        run("board",self.root,"--movie",outside,"--name","Other",expect=1)

    def test_demo_and_no_overwrite(self):
        run("check",self.root)
        run("check",self.root,"--require-plates",expect=1)
        cue=[{"frame":9,"text":"雪 / \u2028 \"A\" \\ B"}]
        score.write_json(self.root/"cues.json",cue)
        run("build",self.root)
        file=self.root/"Assembly.jsx"
        js=file.read_text("utf-8-sig")
        self.assertNotIn("/*EDIT_DATA*/null",js)
        self.assertIn(r"\u96ea",js)
        self.assertNotIn(str(self.root),js)
        self.assertIn("interactive=true",js)
        self.assertNotIn("system.callSystem",js)
        if shutil.which("node"):
            sp.run(["node","-e","new (require('node:vm').Script)(require('node:fs').readFileSync(process.argv[1],'utf8'))",str(file)],check=True)
        run("build",self.root,expect=1)
        run("demo",self.root,expect=1)
        self.assertEqual(js,file.read_text("utf-8-sig"))
        run("build",self.root,"--name","../Outside",expect=1)
        self.assertFalse((self.root.parent/"Outside.jsx").exists())
    def test_gap_overlap_offset_and_ids(self):
        for key,bad in [('start','134'),('start','136'),('accent','285'),('source_frame','-1'),('id','A'),
                        ('id','../file'),('plate','../missing.png'),('plate','/outside.png'),('plate','Pass/../../secret.mov')]:
            with self.subTest(key=key,bad=bad):
                script=example.edit(60)
                script[1][key]=bad
                self.apply(script)
                with self.assertRaises(ValueError):
                    mv.project(self.root)
        self.apply(example.edit(60))
        score.write_json(self.root/"Pass"/"points.json",[[1,1,1]])
        with self.assertRaisesRegex(ValueError,'global frame'):
            mv.project(self.root)
    def test_audio_replaced_without_changing_duration(self):
        f=self.root/"Audio"/"Mix.wav"
        x=score.pcm(f).copy()
        x[12000:14000]=0
        wav(f,x)
        with self.assertRaisesRegex(ValueError,"Audio content"):
            mv.project(self.root)
    def test_log_and_recall(self):
        run("learn",self.root,"--frame",255,"--tags","rest,tempo","--problem","false pulse",
            "--change","keep the hold","--evidence","frame 255","--exception","syncopation","--status","tested")
        data=json.loads(run("recall",self.root,"--tags","rest"))
        self.assertEqual([z["frame"]for z in data],[255])
        self.assertEqual(json.loads(run("recall",self.root,"--tags","chroma")),[])
        self.assertIn("outside",run("learn",self.root,"--frame",720,"--tags","x","--problem","x",
            "--change","x","--evidence","x","--exception","x",expect=1))
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires ffmpeg and ffprobe")
    def test_prior_music_guide_on_a_fresh_project(self):
        track=self.root/"Audio"/"Mix.wav"
        cut=self.root.parent/"cut"
        run("new",cut,"--audio",track,"--beats",self.root/"manual-beats.csv","--fps","30000/1001")
        self.assertEqual(mv.project(cut)["frames"],360)
        self.assertEqual(len([e for e in score.read_table(cut/"events.csv") if e["event"]=="beat"]),17)
        run("new",cut.parent/"other","--audio",track,"--beats",self.root/"manual-beats.csv","--bpm",122,expect=1)
        bad=cut/"wrong.csv"
        bad.write_text("seconds\n1\n0.8\n","utf8")
        run("new",cut.parent/"other","--audio",track,"--beats",bad,expect=1)
        self.assertFalse((cut.parent/"other").exists())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"requires ffmpeg and ffprobe")
    def test_delayed_movie_gets_detected_then_remuxed(self):
        mov=self.root/"Pass"/"Tide.mov"
        sp.run(["ffmpeg","-nostdin","-n","-v","error","-f","lavfi","-i","testsrc2=size=160x90:rate=60:duration=12",
                "-i",str(self.root/"Audio"/"Mix.wav"),"-map","0:v:0","-map","1:a:0","-af","adelay=100:all=1,atrim=duration=12",
                "-c:v","libx264","-threads","2","-preset","ultrafast","-c:a","aac","-b:a","256k",str(mov)],check=True)
        run("check",self.root,"--require-plates")
        run("build",self.root,"--require-plates")
        self.assertIn("Audio alignment",run("review",self.root,mov,expect=1))
        d=score.read_json(self.root/"Review"/"Tide.json")
        self.assertEqual({v['lag_samples']for v in d["sync"]},{4800})
        out=self.root/"joined.mp4"
        run("mux",self.root,mov,out)
        stats=score.read_json(self.root/"Review"/"joined.json")
        self.assertEqual(stats["errors"],[])
        self.assertEqual(stats["frames"],720)
        self.assertTrue(all(abs(v["lag_samples"])<2 for v in stats["sync"]))
        def vsha(file):
            return sp.check_output(["ffmpeg","-nostdin","-v","error","-i",str(file),"-map","0:v","-c:v","copy","-f","hash","-hash","sha256","-"])
        self.assertEqual(vsha(mov),vsha(out))
        bad=self.edit()
        bad[-1]['source_frame']='586'
        self.apply(bad)
        with self.assertRaisesRegex(ValueError,"short"):
            mv.project(self.root,True)


if __name__=="__main__":
    unittest.main()
