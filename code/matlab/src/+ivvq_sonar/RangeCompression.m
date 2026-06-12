classdef RangeCompression
    %RANGECOMPRESSION Matched-filter output with delay and range axes.

    properties
        delay
        range_axis
        samples
    end

    properties (Dependent)
        magnitude
        power
    end

    methods
        function obj = RangeCompression(delay, range_axis, samples)
            obj.delay = delay;
            obj.range_axis = range_axis;
            obj.samples = samples;
        end

        function value = get.magnitude(obj)
            value = abs(obj.samples);
        end

        function value = get.power(obj)
            value = obj.magnitude .^ 2;
        end
    end
end

