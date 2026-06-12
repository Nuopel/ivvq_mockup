function delay = two_way_delay_from_range(range_m, sound_speed)
%TWO_WAY_DELAY_FROM_RANGE Two-way monostatic travel delay from range.

validateattributes(sound_speed, {'numeric'}, {'scalar', 'real', 'finite', 'positive'});
validateattributes(range_m, {'numeric'}, {'real', 'finite', 'nonnegative'});
delay = 2.0 .* range_m ./ sound_speed;
end

