function compressed = range_compress(received, reference_chirp, varargin)
%RANGE_COMPRESS Apply matched filtering and keep the non-negative delay side.

p = inputParser;
p.addParameter('Normalize', true, @(x) islogical(x) && isscalar(x));
p.parse(varargin{:});

normalize = p.Results.Normalize;

compressed_full = ivvq_sonar.matched_filter(received, reference_chirp.samples);
lags_samples = (-numel(reference_chirp.samples)+1 : numel(received)-1).';
positive = lags_samples >= 0;
samples = compressed_full(positive);

if normalize
    peak = max(abs(samples));
    if peak > 0
        samples = samples ./ peak;
    end
end

delay = lags_samples(positive) ./ reference_chirp.parameters.sample_rate;
range_axis = delay .* reference_chirp.parameters.sound_speed ./ 2.0;

compressed = ivvq_sonar.RangeCompression(delay, range_axis, samples);
end

