
function chirp = generate_lfm_chirp(params, varargin)
%GENERATE_LFM_CHIRP Generate a complex LFM chirp for WBS2.

p = inputParser;
p.addParameter('Window', 'rectangular', @(x) ischar(x) || isstring(x));
p.addParameter('Baseband', true, @(x) islogical(x) && isscalar(x));
p.parse(varargin{:});

window = lower(char(p.Results.Window));
baseband = p.Results.Baseband;

n_samples = params.n_samples;
if n_samples < 2
    error('ivvq_sonar:generate_lfm_chirp:TooFewSamples', ...
        'The chirp duration and sample rate must produce at least two samples.');
end

if ~baseband
    highest_frequency = params.carrier_frequency + 0.5 * params.bandwidth;
    if highest_frequency >= 0.5 * params.sample_rate
        error('ivvq_sonar:generate_lfm_chirp:NyquistViolation', ...
            'The passband chirp exceeds the Nyquist frequency.');
    end
end

time = (0:n_samples-1).' / params.sample_rate;
slope = params.bandwidth / params.duration;
start_frequency = -0.5 * params.bandwidth;
if ~baseband
    start_frequency = start_frequency + params.carrier_frequency;
end

phase = 2.0 * pi * (start_frequency .* time + 0.5 * slope .* time.^2);
samples = exp(1i * phase) .* ivvq_sonar.window_values(window, n_samples);

chirp = struct();
chirp.time = time;
chirp.samples = samples;
chirp.parameters = params;
chirp.window = window;
chirp.baseband = baseband;
if baseband
    chirp.kind = 'complex_baseband';
else
    chirp.kind = 'complex_passband';
end
end
