function params = signal_parameters(sound_speed, sample_rate, carrier_frequency, bandwidth, duration)
%SIGNAL_PARAMETERS Build the parameter bundle for the WBS2 sonar signal chain.

validateattributes(sound_speed, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});
validateattributes(sample_rate, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});
validateattributes(carrier_frequency, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});
validateattributes(bandwidth, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});
validateattributes(duration, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});

params = struct();
params.sound_speed = sound_speed;
params.sample_rate = sample_rate;
params.carrier_frequency = carrier_frequency;
params.bandwidth = bandwidth;
params.duration = duration;
params.wavelength = sound_speed / carrier_frequency;
params.n_samples = round(duration * sample_rate);
params.range_resolution = sound_speed / (2.0 * bandwidth);
params.processing_gain_db = 10.0 * log10(bandwidth * duration);
end

