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
class CryptoContinuityTests(unittest.TestCase):
    def setUp(self):
        self.contract = sdk.CryptoReferenceContract(
            "synthetic HMAC-SHA256 fixture v1", "ASCII relative integer v1",
            "fixed public test key only", "deterministic fixture",
            "offline public fixture", "HMAC equality only", "public tag only",
        )

    def compare(self, before, after, contract=None):
        return sdk.compare_crypto_reference(
            before, after, before_contract=self.contract,
            after_contract=self.contract if contract is None else contract,
        )

    def test_reference_shift_preserves_protected_bytes_and_hmac(self):
        import hmac
        s = sdk.Schema("heights", (sdk.Axis("ground", "count"), sdk.Axis("height", "count")))
        target = sdk.make_view(s, "relative", (sdk.Axis("difference", "count"),), ((-1, 1),))
        read = sdk.compile_readout(sdk.identity_view(s), target)
        def payload(a, b):
            value, = read.read("public-fixture", (a, b), units=("count",)*2).value.fractions()
            return str(value).encode("ascii")
        before = payload(100, 107)
        for c in (-1000, -1, 0, 1, 1000, Q(3, 7)):
            after = payload(100+c, 107+c)
            self.assertEqual(self.compare(before, after).status, "DECLARED_MATCH")
            self.assertEqual(hmac.digest(b"public demo key", before, "sha256"),
                             hmac.digest(b"public demo key", after, "sha256"))
        self.assertEqual(self.compare(before, payload(100, 108)).differences, ("protected_bytes",))

    def test_absolute_encoding_and_every_changed_contract_field_refuse(self):
        from dataclasses import fields, replace
        self.assertEqual(self.compare(b"100", b"110").status, "MISMATCH")
        for field in fields(self.contract):
            changed = replace(self.contract, **{field.name: "different public descriptor"})
            result = self.compare(b"7", b"7", changed)
            self.assertEqual(result.status, "MISMATCH")
            self.assertEqual(result.differences, (field.name,))
        changed = replace(self.contract, adversary_model="stronger adversary")
        self.assertEqual(self.compare(b"7", b"8", changed).differences,
                         ("protected_bytes", "adversary_model"))

    def test_invalid_public_inputs_refuse(self):
        from dataclasses import replace
        for value in ("7", bytearray(b"7"), None):
            with self.assertRaises(ValueError):
                self.compare(b"7", value)
        with self.assertRaises(ValueError):
            self.compare(b"7", b"7", {})
        with self.assertRaises(ValueError):
            replace(self.contract, encoding=" ")

class ReferenceNeutralityTests(unittest.TestCase):
    def test_uniform_exact_shifts_preserve_all_pairs_and_order(self):
        before = {"A": Q(7, 3), "B": Q(-2, 5), "C": Q(7, 3), "D": 0}
        for shift in (0, -1000, 1000, Q(13, 17), Q(-5, 19)):
            after = {k: v + shift for k, v in reversed(tuple(before.items()))}
            result = sdk.check_reference_neutrality(before, after)
            self.assertEqual((result.status, result.common_shift, result.relative_offset_changes),
                             ("UNIFORM_SHIFT", shift, ()))
            for i in before:
                for j in before:
                    self.assertEqual(before[i]-before[j], after[i]-after[j])
                    self.assertEqual(before[i] > before[j], after[i] > after[j])

    def test_nonuniform_shift_and_scaling_refused_even_if_order_preserved(self):
        before = {"A": 1, "B": 2, "C": 3}
        for after in ({"A": 11, "B": 12, "C": 14}, {"A": 2, "B": 4, "C": 6}):
            result = sdk.check_reference_neutrality(before, after)
            self.assertEqual(result.status, "NONUNIFORM_SHIFT")
            self.assertIsNone(result.common_shift)
            self.assertTrue(result.relative_offset_changes)
        self.assertEqual(sdk.check_reference_neutrality(before, {"A": 11, "B": 12, "C": 14})
                         .relative_offset_changes, (("C", Q(1)),))

    def test_identity_exactness_and_input_refusal(self):
        result = sdk.check_reference_neutrality({"a": "1/3", "b": "2/3"}, {"b": "1", "a": "2/3"})
        self.assertEqual(result.common_shift, Q(1, 3))
        for before, after in (({"a": 1}, {"a": 2}),
                              ({"a": 1, "b": 2}, {"a": 2, "c": 3}),
                              ({"a": True, "b": 2}, {"a": 2, "b": 3}),
                              ({"a": 1, "b": 2}, {"a": 2.0, "b": 3}),
                              ({"a": 1, "b": 2}, {"a": "1/0", "b": 3}),
                              ({"": 1, "b": 2}, {"": 2, "b": 3})):
            with self.assertRaises(ValueError):
                sdk.check_reference_neutrality(before, after)

class PublicAssuranceTests(unittest.TestCase):
    def test_exact_ledger_projection_and_changes(self):
        state = sdk.LedgerReferenceState(b'{"owner":"a","balance":7}', Q(2,3))
        for c in (0, -100, Q(5,7)):
            shifted = sdk.shift_ledger_reference(state, c)
            self.assertEqual(shifted.reference, state.reference + c)
            self.assertEqual(sdk.check_ledger_reference(state, shifted), "LEDGER_UNCHANGED")
            self.assertEqual(shifted.ledger_bytes, state.ledger_bytes)
        self.assertEqual(sdk.check_ledger_reference(state, sdk.LedgerReferenceState(
            b'{"owner":"b","balance":7}', Q(2,3))), "LEDGER_CHANGED")
        with self.assertRaises(ValueError):
            sdk.shift_ledger_reference(state, 1.0)
        with self.assertRaises(ValueError):
            sdk.LedgerReferenceState(bytearray(b"public"), 0)

    def test_public_certificate_replay_and_tamper_refusal(self):
        import copy
        import json
        certificate = sdk.generate_public_assurance_certificate()
        self.assertEqual(certificate["status"], "PASS")
        self.assertEqual(certificate["check_count"], len(certificate["checks"]))
        self.assertEqual(sdk.verify_public_assurance_certificate(json.loads(json.dumps(certificate))),
                         certificate["content_sha256"])
        altered = copy.deepcopy(certificate)
        altered["checks"][0]["result"] = "NONUNIFORM_SHIFT"
        with self.assertRaises(ValueError):
            sdk.verify_public_assurance_certificate(altered)
        altered = copy.deepcopy(certificate)
        altered["sdk_source_sha256"]["public_assurance.py"] = "0"*64
        with self.assertRaises(ValueError):
            sdk.verify_public_assurance_certificate(altered)

