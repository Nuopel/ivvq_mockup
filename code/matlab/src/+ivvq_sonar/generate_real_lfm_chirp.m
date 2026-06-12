function chirp = generate_real_lfm_chirp(params, varargin)
%GENERATE_REAL_LFM_CHIRP Generate the real passband LFM chirp for WBS2.

p = inputParser;
p.addParameter('Window', 'rectangular', @(x) ischar(x) || isstring(x));
p.parse(varargin{:});

window = lower(char(p.Results.Window));

n_samples = params.n_samples;
if n_samples < 2
    error('ivvq_sonar:generate_real_lfm_chirp:TooFewSamples', ...
        'The chirp duration and sample rate must produce at least two samples.');
end

highest_frequency = params.carrier_frequency + 0.5 * params.bandwidth;
if highest_frequency >= 0.5 * params.sample_rate
    error('ivvq_sonar:generate_real_lfm_chirp:NyquistViolation', ...
        'The real passband chirp exceeds the Nyquist frequency.');
end

time = (0:n_samples-1).' / params.sample_rate;
slope = params.bandwidth / params.duration;
start_frequency = params.carrier_frequency - 0.5 * params.bandwidth;
phase = 2.0 * pi * (start_frequency .* time + 0.5 * slope .* time.^2);
samples = cos(phase) .* ivvq_sonar.window_values(window, n_samples);

chirp = struct();
chirp.time = time;
chirp.samples = samples;
chirp.parameters = params;
chirp.window = window;
chirp.baseband = false;
chirp.kind = 'real_passband';
end
