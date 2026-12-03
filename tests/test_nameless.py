import unittest

from examples.nameless import App, Lam, Var, beta, evaluate, shift, step, substitute


I = Lam(Var(0))
K = Lam(Lam(Var(1)))
SELF = Lam(App(Var(0), Var(0)))
OMEGA = App(SELF, SELF)


class NamelessTests(unittest.TestCase):
    def test_shift_protects_local_binder(self):
        self.assertEqual(shift(Lam(App(Var(0), Var(1))), 1),
                         Lam(App(Var(0), Var(2))))

    def test_shift_round_trip(self):
        term = Lam(App(Var(0), Var(1)))
        self.assertEqual(shift(shift(term, 1), -1), term)

    def test_shift_cannot_capture(self):
        with self.assertRaises(ValueError):
            shift(Lam(Var(1)), -1)

    def test_substitution_lifts_open_replacement(self):
        self.assertEqual(substitute(Lam(Var(1)), 0, Var(0)), Lam(Var(1)))

    def test_open_beta_does_not_capture(self):
        self.assertEqual(beta(Lam(Var(1)), Var(0)), Lam(Var(1)))

    def test_open_beta_removes_outer_slot(self):
        self.assertEqual(beta(Var(1), I), Var(0))

    def test_cbv_evaluates_function_first(self):
        term = App(App(I, K), App(I, K))
        self.assertEqual(step(term), App(K, App(I, K)))

    def test_cbv_evaluates_argument_before_beta(self):
        self.assertEqual(step(App(I, App(I, I))), App(I, I))

    def test_no_reduction_under_lambda(self):
        self.assertIsNone(step(Lam(OMEGA)))

    def test_result_at_exact_fuel_limit(self):
        self.assertEqual(evaluate(App(App(K, I), K), fuel=2), I)

    def test_cbv_does_not_skip_divergent_unused_argument(self):
        with self.assertRaises(TimeoutError):
            evaluate(App(Lam(I), OMEGA), fuel=5)

    def test_stuck_open_term_is_not_a_value(self):
        with self.assertRaisesRegex(ValueError, "stuck"):
            evaluate(App(Var(0), I))


if __name__ == "__main__":
    unittest.main()
