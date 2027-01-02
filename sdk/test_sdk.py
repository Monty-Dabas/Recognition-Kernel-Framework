"""Focused checks of the SDK boundary and fixed-word exact transfer."""
from fractions import Fraction as Q
import random
import unittest
import recognition_sdk as sdk
from applications.recognition_unified import representation as rep
from applications.recognition_unified.engine import mv

def example(n=4):
    schema = sdk.Schema("sample", tuple(sdk.Axis(f"x{i}", "count") for i in range(n)))
    identity = sdk.identity_view(schema)
    target = sdk.make_view(schema, "target", (sdk.Axis("observable", "count"),),
                           (tuple(int(i == 0) for i in range(n)),))
    rotate = sdk.View(schema, schema, tuple(tuple(int(j == (i+1)%n) for j in range(n))
                                           for i in range(n)))
    scale = sdk.View(schema, schema, tuple(tuple((2 if i == 0 else 1)*int(i == j)
                                                for j in range(n)) for i in range(n)))
    return schema, identity, target, {"rotate": rotate, "scale": scale}

class SDKTests(unittest.TestCase):
    def test_existing_compiler_identity(self):
        self.assertIs(sdk.compile_prepared, rep.compile_prepared)
        self.assertIs(sdk.compile_transfer, rep.transfer)
        self.assertIs(sdk.compile_encoder, rep.compile_encoder)

    def test_typed_readout_and_units(self):
        _, src, target, _ = example()
        read = sdk.compile_readout(src, target)
        self.assertEqual(read.read("sample-1", ["3/4", 2, 3, 4], units=["count"]*4).value.fractions(),
                         (Q(3,4),))
        for values, units, record in (([1,2,3,4],["V"]*4,"x"),([1,2.0,3,4],["count"]*4,"x"),
                                      ([1,2,3],["count"]*4,"x"),([True,2,3,4],["count"]*4,"x"),
                                      ([1,2,3,4],["count"]*4,""),("1234",["count"]*4,"x")):
            with self.assertRaises(ValueError):
                read.read(record, values, units=units)

    def test_inconsistent_observations_refuse(self):
        schema, _, target, _ = example()
        dependent = sdk.make_view(schema, "duplicated", (sdk.Axis("a","count"),sdk.Axis("b","count")),
                                  ((1,0,0,0),(2,0,0,0)))
        read = sdk.compile_readout(dependent, target)
        self.assertEqual(read.read("good", (3,6), units=("count","count")).value.fractions(), (3,))
        with self.assertRaises(ValueError):
            read.read("bad", (3,7), units=("count","count"))

    def test_future_order_and_exact_rational_equivalence(self):
        rng = random.Random(107)
        schema, src, target, actions = example()
        # Use noncommuting scale and cyclic rotation; preserve word order and signs.
        for word in ((), ("rotate", "scale"), ("scale", "rotate"),
                     ("scale","rotate","rotate","scale") * 3):
            compiled = sdk.compile_word_readout(src,target,actions,word)
            for i in range(20):
                x = tuple(Q(rng.randrange(-10,11),rng.randrange(1,8)) for _ in schema.axes)
                state = x
                for name in word:
                    state = mv(actions[name].matrix, state)
                expected = mv(target.matrix, state)
                answer = compiled.read(f"record-{i}",x,units=("count",)*len(x))
                self.assertEqual(answer.value.fractions(),expected)
                self.assertEqual(answer.record,f"record-{i}")

    def test_fixed_word_target_becomes_visible_or_blind(self):
        schema, _, target, actions = example()
        partial = sdk.make_view(schema,"only x1",(sdk.Axis("x1","count"),),((0,1,0,0),))
        compiled = sdk.compile_word_readout(partial,target,actions,("rotate",))
        self.assertEqual(compiled.read("r",(7,),units=("count",)).value.fractions(),(7,))
        with self.assertRaises(ValueError):
            sdk.compile_word_readout(partial,target,actions,())
        with self.assertRaises(ValueError):
            sdk.compile_word_readout(partial,target,actions,("rotate","rotate"))

    def test_invalid_action_even_unused_and_word_limits(self):
        schema, src, target, actions = example()
        for bad in (("unknown",), ("rotate",)*257, "rotate"):
            with self.assertRaises(ValueError):
                sdk.compile_word_readout(src,target,actions,bad)
        bad_schema = sdk.Schema("other",schema.axes)
        bad_view = sdk.View(schema,bad_schema,src.matrix)
        with self.assertRaises(ValueError):
            sdk.compile_word_readout(src,target,dict(actions,bad=bad_view),())

    def test_rank_zero_and_signed_rational_action(self):
        schema, src, _, actions = example()
        target = sdk.make_view(schema,"zero",(sdk.Axis("zero","count"),),((0,0,0,0),))
        negative = sdk.View(schema,schema,tuple(tuple(Q(-3,2)*int(i==j) for j in range(4))
                                                for i in range(4)))
        actions = dict(actions,negative=negative)
        got = sdk.compile_word_readout(src,target,actions,("negative","rotate"))
        self.assertEqual(got.read("zero",(1,2,3,4),units=("count",)*4).value.fractions(),(0,))

class GuardAudit(unittest.TestCase):
    def test_identity_guard_vs_existing_transfer_with_rational_and_mixed_units(self):
        schema=sdk.Schema("units",(sdk.Axis("a","V"),sdk.Axis("b","K"),sdk.Axis("c","V")))
        src=sdk.identity_view(schema)
        target=sdk.make_view(schema,"task",(sdk.Axis("volts","V"),sdk.Axis("temp","K")),
                             ((Q(-5,7),0,Q(2,3)),(0,Q(4,5),0)))
        compiled=sdk.compile_readout(src,target)
        for i in range(21):
            values=(Q(i-9,5),Q(i,17),Q(19-i,13))
            expected=rep.transfer(src,target).apply(rep.encode(src,str(i),values))
            self.assertEqual(compiled.read(str(i),values,units=("V","K","V")),expected)
        partial=sdk.make_view(schema,"partial",(sdk.Axis("a","V"),),((1,0,0),))
        with self.assertRaises(ValueError):
            sdk.compile_readout(partial,target)
        with self.assertRaises(ValueError):
            sdk.compile_readout(src,sdk.identity_view(sdk.Schema("other",schema.axes)))

    def test_signed_pullback_matches_generic_48_cases_and_fallback(self):
        rng=random.Random(382)
        for _ in range(48):
            n=rng.randrange(2,8)
            schema,src,_,actions=example(n)
            target=sdk.make_view(schema,"dense",(sdk.Axis("sum","count"),),
                                 (tuple(Q(rng.randrange(-5,6),rng.randrange(1,6))
                                        for _ in range(n)),))
            p=list(range(n));rng.shuffle(p)
            signs=[rng.choice((-1,1)) for _ in range(n)]
            signed=sdk.View(schema,schema,tuple(tuple(signs[i]*int(j==p[i]) for j in range(n))
                                                for i in range(n)))
            actions["signed"]=signed
            # Scaled action is non-monomial for this strict guard.
            word=tuple(rng.choice(("rotate","signed","scale")) for _ in range(6))
            if rng.randrange(2):
                word=tuple(rng.choice(("rotate","signed")) for _ in range(6))
            pulled=target
            for name in reversed(word):
                pulled=rep.compose(actions[name],pulled)
            compiled=sdk.compile_word_readout(src,target,actions,word)
            self.assertEqual(compiled.target,pulled)
            vals=tuple(Q(rng.randrange(-5,6),rng.randrange(1,8)) for _ in range(n))
            self.assertEqual(compiled.read("r",vals,units=("count",)*n),
                             rep.transfer(src,pulled).apply(rep.encode(src,"r",vals)))

class ManifestTest(unittest.TestCase):
    def test_pinned_sources(self):
        self.assertEqual(sdk.verify_engine_sources(),"cf0b368ff476c187e0c45db598b3f78c9ce4ad05")

class SovereignSafetyTests(unittest.TestCase):
    def test_finite_reference_and_journal(self):
        from recognition_sdk.sovereign_safety import verify_reference
        result = verify_reference()
        self.assertEqual(result["model"]["abstract_states"],350)
        self.assertEqual(result["model"]["transitions"],28700)
        self.assertEqual(result["model"]["native_crossings"],0)
        self.assertEqual(result["journal_smoke"],"PASS")
        self.assertFalse(result["crypto_hardness_assumed"])
        self.assertFalse(result["hardware_or_production_certified"])
