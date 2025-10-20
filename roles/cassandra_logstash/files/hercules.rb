require "logstash/environment"
require "java"
require "hercules-jars/hercules-elk-adapter.jar"

ElasticAdapterUtil = Java::RuKonturVostokHerculesLegacyElkAdapterUtil::ElasticAdapterUtil
EventWriterUtil = Java::RuKonturVostokHerculesGateClientUtil::EventWriterUtil
HerculesEvent = Java::RuKonturVostokHerculesProtocol::Event

module LogStash
  module Hercules
    extend self

    include LogStash::Util::Loggable

    def create_hercules_events(events, index)
      correct_events = java.util.ArrayList.new()
      for i in 0..events.size()-1
        created_event = ElasticAdapterUtil.create_event(events.get(i), index)
        if created_event.isOk()
          correct_events.add(created_event.get())
        else
          logger.warn(created_event.getError().getErrorInfo())
        end
      end
      hercules_events_array = Array.new(correct_events.size())
      convert_list_to_array(correct_events, hercules_events_array)
      EventWriterUtil.to_bytes(hercules_events_array.to_java(HerculesEvent))
      rescue => e
        logger.error(e.message)
    end

    def convert_list_to_array(list, array)
      for i in 0..list.size()-1
        array[i] = list.get(i)
      end
    end

  end
end
