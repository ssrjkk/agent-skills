#![no_std]

use embedded_hal::digital::InputPin;

/// Three consecutive samples in the same state confirm a transition.
/// Sample periodically; the caller is responsible for the cadence.
#[derive(Default)]
pub struct Debouncer {
    stable: bool,
    differing: u8,
}

impl Debouncer {
    /// Returns the new logical level only when it changes.
    pub fn sample(&mut self, raw: bool) -> Option<bool> {
        if raw == self.stable {
            self.differing = 0;
            return None;
        }
        self.differing += 1;
        if self.differing < 3 {
            return None;
        }
        self.stable = raw;
        self.differing = 0;
        Some(raw)
    }

    /// For a button wired active-low; errors leave the state untouched.
    pub fn sample_active_low<P: InputPin>(&mut self, pin: &mut P) -> Result<Option<bool>, P::Error> {
        Ok(self.sample(pin.is_low()?))
    }
}

#[cfg(test)]
mod tests {
    use super::Debouncer;

    use embedded_hal::digital::{ErrorKind, ErrorType, InputPin};

    struct FakePin(Result<bool, ErrorKind>);

    impl ErrorType for FakePin {
        type Error = ErrorKind;
    }

    impl InputPin for FakePin {
        fn is_high(&mut self) -> Result<bool, Self::Error> {
            self.0.map(|low| !low)
        }

        fn is_low(&mut self) -> Result<bool, Self::Error> {
            self.0
        }
    }

    #[test]
    fn active_low_treats_failed_reads_as_no_sample() {
        let mut d = Debouncer::default();
        let mut pin = FakePin(Ok(true));
        assert_eq!(d.sample_active_low(&mut pin), Ok(None));
        pin.0 = Err(ErrorKind::Other);
        assert_eq!(d.sample_active_low(&mut pin), Err(ErrorKind::Other));
        pin.0 = Ok(true);
        assert_eq!(d.sample_active_low(&mut pin), Ok(None));
        assert_eq!(d.sample_active_low(&mut pin), Ok(Some(true)));
    }

    #[test]
    fn rejects_chatter_and_reports_a_stable_press_and_release() {
        let mut d = Debouncer::default();
        let observed = [true, false, true, true, true, true, false, false, false]
            .map(|raw| d.sample(raw));
        assert_eq!(observed, [None, None, None, None, Some(true), None, None, None, Some(false)]);
    }
}
