<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.44.0" styleCategories="Symbology">
  <renderer-v2 type="categorizedSymbol" attr="code_icone" symbollevels="0" enableorderby="0" forceraster="0" referencescale="-1">
    <categories>
      <category render="true" symbol="0" value="EAU-09" label="Caniveau de drainage" type="string" />
      <category render="true" symbol="1" value="TRA-05" label="Bac / traversée" type="string" />
      <category render="true" symbol="2" value="AGR-01" label="Couloir de transhumance" type="string" />
      <category render="true" symbol="3" value="ENE-05" label="Barrage" type="string" />
      <category render="true" symbol="4" value="ENV-04" label="Érosion côtière" type="string" />
      <category render="true" symbol="5" value="NULL" label="Code inconnu ou vide" type="NULL" />
    </categories>
    <symbols>
      <symbol alpha="1" name="0" type="line" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
        <layer class="SimpleLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="round" name="capstyle" type="QString" />
            <Option value="5;2" name="customdash" type="QString" />
            <Option value="MM" name="customdash_unit" type="QString" />
            <Option value="0" name="dash_pattern_offset" type="QString" />
            <Option value="MM" name="dash_pattern_offset_unit" type="QString" />
            <Option value="round" name="joinstyle" type="QString" />
            <Option value="123,75,42,255" name="line_color" type="QString" />
            <Option value="solid" name="line_style" type="QString" />
            <Option value="0.4" name="line_width" type="QString" />
            <Option value="MM" name="line_width_unit" type="QString" />
            <Option value="0" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="use_custom_dash" type="QString" />
          </Option>
        </layer>
        <layer class="MarkerLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="5" name="interval" type="QString" />
            <Option value="MM" name="interval_unit" type="QString" />
            <Option value="0" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="offset_along_line" type="QString" />
            <Option value="MM" name="offset_along_line_unit" type="QString" />
            <Option value="true" name="place_on_every_part" type="bool" />
            <Option value="Interval" name="placements" type="QString" />
            <Option value="1" name="rotate" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 50500" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
          <symbol alpha="1" name="@0@1" type="marker" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
            <layer class="SvgMarker" enabled="1" pass="0" locked="0">
              <Option type="Map">
                <Option value="0" name="angle" type="QString" />
                <Option value="123,75,42,255" name="color" type="QString" />
                <Option value="0" name="fixedAspectRatio" type="QString" />
                <Option value="1" name="horizontal_anchor_point" type="QString" />
                <Option value="base64:PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0Ij48dGl0bGU+bW90aWYgZmxlY2hlX291dmVydGU8L3RpdGxlPjxwYXRoIGQ9Ik03IDMuNSBMMTkgMTIgTDcgMjAuNSBMNyAxNy4yIEwxNC42IDEyIEw3IDYuOCBaIiBmaWxsPSJwYXJhbShmaWxsKSAjMUExQTFBIi8+PC9zdmc+Cg==" name="name" type="QString" />
                <Option value="0,0" name="offset" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="123,75,42,255" name="outline_color" type="QString" />
                <Option value="0" name="outline_width" type="QString" />
                <Option value="MM" name="outline_width_unit" type="QString" />
                <Option value="diameter" name="scale_method" type="QString" />
                <Option value="1.6" name="size" type="QString" />
                <Option value="MM" name="size_unit" type="QString" />
                <Option value="1" name="vertical_anchor_point" type="QString" />
              </Option>
            </layer>
          </symbol>
        </layer>
      </symbol>
      <symbol alpha="1" name="1" type="line" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
        <layer class="SimpleLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="flat" name="capstyle" type="QString" />
            <Option value="2;1.2" name="customdash" type="QString" />
            <Option value="MM" name="customdash_unit" type="QString" />
            <Option value="0" name="dash_pattern_offset" type="QString" />
            <Option value="MM" name="dash_pattern_offset_unit" type="QString" />
            <Option value="round" name="joinstyle" type="QString" />
            <Option value="74,74,72,255" name="line_color" type="QString" />
            <Option value="solid" name="line_style" type="QString" />
            <Option value="0.5" name="line_width" type="QString" />
            <Option value="MM" name="line_width_unit" type="QString" />
            <Option value="0" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="1" name="use_custom_dash" type="QString" />
          </Option>
        </layer>
        <layer class="MarkerLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="10" name="interval" type="QString" />
            <Option value="MM" name="interval_unit" type="QString" />
            <Option value="0" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="offset_along_line" type="QString" />
            <Option value="MM" name="offset_along_line_unit" type="QString" />
            <Option value="true" name="place_on_every_part" type="bool" />
            <Option value="CentralPoint" name="placements" type="QString" />
            <Option value="1" name="rotate" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 50500 AND with_variable('g', transform($geometry, @layer_crs, 'EPSG:4326'), length(transform(@g, 'EPSG:4326', 'EPSG:3857')) * cos(radians(y(centroid(@g))))) * 1000 / @map_scale &gt;= 15" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
          <symbol alpha="1" name="@1@1" type="marker" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
            <layer class="SvgMarker" enabled="1" pass="0" locked="0">
              <Option type="Map">
                <Option value="0" name="angle" type="QString" />
                <Option value="74,74,72,255" name="color" type="QString" />
                <Option value="0" name="fixedAspectRatio" type="QString" />
                <Option value="1" name="horizontal_anchor_point" type="QString" />
                <Option value="base64:PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0Ij48dGl0bGU+bW90aWYgYmFjPC90aXRsZT48cGF0aCBkPSJNMi41IDEzIEgyMS41IEwxOCAxOC41IEg2IFogTTggNy41IEgxNS41IFYxMyBIOCBaIiBmaWxsPSIjRkZGRkZGIiBzdHJva2U9IiNGRkZGRkYiIHN0cm9rZS13aWR0aD0iMyIgc3Ryb2tlLWxpbmVqb2luPSJyb3VuZCIvPjxwYXRoIGQ9Ik0yLjUgMTMgSDIxLjUgTDE4IDE4LjUgSDYgWiIgZmlsbD0icGFyYW0oZmlsbCkgIzFBMUExQSIvPjxyZWN0IHg9IjgiIHk9IjcuNSIgd2lkdGg9IjcuNSIgaGVpZ2h0PSI1IiBmaWxsPSJwYXJhbShmaWxsKSAjMUExQTFBIi8+PC9zdmc+Cg==" name="name" type="QString" />
                <Option value="0,0" name="offset" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="74,74,72,255" name="outline_color" type="QString" />
                <Option value="0" name="outline_width" type="QString" />
                <Option value="MM" name="outline_width_unit" type="QString" />
                <Option value="diameter" name="scale_method" type="QString" />
                <Option value="5" name="size" type="QString" />
                <Option value="MM" name="size_unit" type="QString" />
                <Option value="1" name="vertical_anchor_point" type="QString" />
              </Option>
            </layer>
          </symbol>
        </layer>
      </symbol>
      <symbol alpha="1" name="2" type="line" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
        <layer class="SimpleLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="round" name="capstyle" type="QString" />
            <Option value="5;2" name="customdash" type="QString" />
            <Option value="MM" name="customdash_unit" type="QString" />
            <Option value="0" name="dash_pattern_offset" type="QString" />
            <Option value="MM" name="dash_pattern_offset_unit" type="QString" />
            <Option value="round" name="joinstyle" type="QString" />
            <Option value="46,125,79,255" name="line_color" type="QString" />
            <Option value="solid" name="line_style" type="QString" />
            <Option value="0.3" name="line_width" type="QString" />
            <Option value="MM" name="line_width_unit" type="QString" />
            <Option value="1.4" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="use_custom_dash" type="QString" />
          </Option>
        </layer>
        <layer class="SimpleLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="round" name="capstyle" type="QString" />
            <Option value="5;2" name="customdash" type="QString" />
            <Option value="MM" name="customdash_unit" type="QString" />
            <Option value="0" name="dash_pattern_offset" type="QString" />
            <Option value="MM" name="dash_pattern_offset_unit" type="QString" />
            <Option value="round" name="joinstyle" type="QString" />
            <Option value="46,125,79,255" name="line_color" type="QString" />
            <Option value="solid" name="line_style" type="QString" />
            <Option value="0.3" name="line_width" type="QString" />
            <Option value="MM" name="line_width_unit" type="QString" />
            <Option value="-1.4" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="use_custom_dash" type="QString" />
          </Option>
        </layer>
        <layer class="MarkerLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="9" name="interval" type="QString" />
            <Option value="MM" name="interval_unit" type="QString" />
            <Option value="0" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="offset_along_line" type="QString" />
            <Option value="MM" name="offset_along_line_unit" type="QString" />
            <Option value="true" name="place_on_every_part" type="bool" />
            <Option value="Interval" name="placements" type="QString" />
            <Option value="1" name="rotate" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 50500" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
          <symbol alpha="1" name="@2@1" type="marker" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
            <layer class="SvgMarker" enabled="1" pass="0" locked="0">
              <Option type="Map">
                <Option value="0" name="angle" type="QString" />
                <Option value="46,125,79,255" name="color" type="QString" />
                <Option value="0" name="fixedAspectRatio" type="QString" />
                <Option value="1" name="horizontal_anchor_point" type="QString" />
                <Option value="base64:PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0Ij48dGl0bGU+bW90aWYgY2hldnJvbjwvdGl0bGU+PHBhdGggZD0iTTUgMyBMMTMgMyBMMjEgMTIgTDEzIDIxIEw1IDIxIEwxMyAxMiBaIiBmaWxsPSJwYXJhbShmaWxsKSAjMUExQTFBIi8+PC9zdmc+Cg==" name="name" type="QString" />
                <Option value="0,0" name="offset" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="46,125,79,255" name="outline_color" type="QString" />
                <Option value="0" name="outline_width" type="QString" />
                <Option value="MM" name="outline_width_unit" type="QString" />
                <Option value="diameter" name="scale_method" type="QString" />
                <Option value="2.2" name="size" type="QString" />
                <Option value="MM" name="size_unit" type="QString" />
                <Option value="1" name="vertical_anchor_point" type="QString" />
              </Option>
            </layer>
          </symbol>
        </layer>
      </symbol>
      <symbol alpha="1" name="3" type="line" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
        <layer class="SimpleLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="round" name="capstyle" type="QString" />
            <Option value="5;2" name="customdash" type="QString" />
            <Option value="MM" name="customdash_unit" type="QString" />
            <Option value="0" name="dash_pattern_offset" type="QString" />
            <Option value="MM" name="dash_pattern_offset_unit" type="QString" />
            <Option value="round" name="joinstyle" type="QString" />
            <Option value="74,74,72,255" name="line_color" type="QString" />
            <Option value="solid" name="line_style" type="QString" />
            <Option value="1.0" name="line_width" type="QString" />
            <Option value="MM" name="line_width_unit" type="QString" />
            <Option value="0" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="use_custom_dash" type="QString" />
          </Option>
        </layer>
        <layer class="MarkerLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="3.0" name="interval" type="QString" />
            <Option value="MM" name="interval_unit" type="QString" />
            <Option value="1.1" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="offset_along_line" type="QString" />
            <Option value="MM" name="offset_along_line_unit" type="QString" />
            <Option value="true" name="place_on_every_part" type="bool" />
            <Option value="Interval" name="placements" type="QString" />
            <Option value="1" name="rotate" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="offset" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="if(attribute(@feature, 'cote_inverse') = 1, -1.1, 1.1)" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 50500" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
          <symbol alpha="1" name="@3@1" type="marker" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
            <layer class="SvgMarker" enabled="1" pass="0" locked="0">
              <Option type="Map">
                <Option value="0" name="angle" type="QString" />
                <Option value="74,74,72,255" name="color" type="QString" />
                <Option value="0" name="fixedAspectRatio" type="QString" />
                <Option value="1" name="horizontal_anchor_point" type="QString" />
                <Option value="base64:PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0Ij48dGl0bGU+bW90aWYgZGVudF9yZWN0PC90aXRsZT48cmVjdCB4PSI1IiB5PSIwIiB3aWR0aD0iMTQiIGhlaWdodD0iMjQiIGZpbGw9InBhcmFtKGZpbGwpICMxQTFBMUEiLz48L3N2Zz4K" name="name" type="QString" />
                <Option value="0,0" name="offset" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="74,74,72,255" name="outline_color" type="QString" />
                <Option value="0" name="outline_width" type="QString" />
                <Option value="MM" name="outline_width_unit" type="QString" />
                <Option value="diameter" name="scale_method" type="QString" />
                <Option value="1.5" name="size" type="QString" />
                <Option value="MM" name="size_unit" type="QString" />
                <Option value="1" name="vertical_anchor_point" type="QString" />
              </Option>
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString" />
                  <Option name="properties" type="Map">
                    <Option name="angle" type="Map">
                      <Option value="true" name="active" type="bool" />
                      <Option value="if(attribute(@feature, 'cote_inverse') = 1, 180, 0)" name="expression" type="QString" />
                      <Option value="3" name="type" type="int" />
                    </Option>
                  </Option>
                  <Option value="collection" name="type" type="QString" />
                </Option>
              </data_defined_properties>
            </layer>
          </symbol>
        </layer>
      </symbol>
      <symbol alpha="1" name="4" type="line" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
        <layer class="SimpleLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="round" name="capstyle" type="QString" />
            <Option value="5;2" name="customdash" type="QString" />
            <Option value="MM" name="customdash_unit" type="QString" />
            <Option value="0" name="dash_pattern_offset" type="QString" />
            <Option value="MM" name="dash_pattern_offset_unit" type="QString" />
            <Option value="round" name="joinstyle" type="QString" />
            <Option value="46,125,79,255" name="line_color" type="QString" />
            <Option value="solid" name="line_style" type="QString" />
            <Option value="0.6" name="line_width" type="QString" />
            <Option value="MM" name="line_width_unit" type="QString" />
            <Option value="0" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="use_custom_dash" type="QString" />
          </Option>
        </layer>
        <layer class="MarkerLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="3.2" name="interval" type="QString" />
            <Option value="MM" name="interval_unit" type="QString" />
            <Option value="1.1" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="offset_along_line" type="QString" />
            <Option value="MM" name="offset_along_line_unit" type="QString" />
            <Option value="true" name="place_on_every_part" type="bool" />
            <Option value="Interval" name="placements" type="QString" />
            <Option value="1" name="rotate" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="offset" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="if(attribute(@feature, 'cote_inverse') = 1, -1.1, 1.1)" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 50500" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
          <symbol alpha="1" name="@4@1" type="marker" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
            <layer class="SvgMarker" enabled="1" pass="0" locked="0">
              <Option type="Map">
                <Option value="0" name="angle" type="QString" />
                <Option value="46,125,79,255" name="color" type="QString" />
                <Option value="0" name="fixedAspectRatio" type="QString" />
                <Option value="1" name="horizontal_anchor_point" type="QString" />
                <Option value="base64:PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0Ij48dGl0bGU+bW90aWYgZGVudF90cmk8L3RpdGxlPjxwYXRoIGQ9Ik0xIDAgTDIzIDAgTDEyIDI0IFoiIGZpbGw9InBhcmFtKGZpbGwpICMxQTFBMUEiLz48L3N2Zz4K" name="name" type="QString" />
                <Option value="0,0" name="offset" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="46,125,79,255" name="outline_color" type="QString" />
                <Option value="0" name="outline_width" type="QString" />
                <Option value="MM" name="outline_width_unit" type="QString" />
                <Option value="diameter" name="scale_method" type="QString" />
                <Option value="1.8" name="size" type="QString" />
                <Option value="MM" name="size_unit" type="QString" />
                <Option value="1" name="vertical_anchor_point" type="QString" />
              </Option>
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString" />
                  <Option name="properties" type="Map">
                    <Option name="angle" type="Map">
                      <Option value="true" name="active" type="bool" />
                      <Option value="if(attribute(@feature, 'cote_inverse') = 1, 180, 0)" name="expression" type="QString" />
                      <Option value="3" name="type" type="int" />
                    </Option>
                  </Option>
                  <Option value="collection" name="type" type="QString" />
                </Option>
              </data_defined_properties>
            </layer>
          </symbol>
        </layer>
        <layer class="MarkerLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="6.0" name="interval" type="QString" />
            <Option value="MM" name="interval_unit" type="QString" />
            <Option value="1.1" name="offset" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="0" name="offset_along_line" type="QString" />
            <Option value="MM" name="offset_along_line_unit" type="QString" />
            <Option value="true" name="place_on_every_part" type="bool" />
            <Option value="Interval" name="placements" type="QString" />
            <Option value="1" name="rotate" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="offset" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="if(attribute(@feature, 'cote_inverse') = 1, -1.1, 1.1)" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &gt; 50500" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
          <symbol alpha="1" name="@4@1" type="marker" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
            <layer class="SvgMarker" enabled="1" pass="0" locked="0">
              <Option type="Map">
                <Option value="0" name="angle" type="QString" />
                <Option value="46,125,79,255" name="color" type="QString" />
                <Option value="0" name="fixedAspectRatio" type="QString" />
                <Option value="1" name="horizontal_anchor_point" type="QString" />
                <Option value="base64:PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0Ij48dGl0bGU+bW90aWYgZGVudF90cmk8L3RpdGxlPjxwYXRoIGQ9Ik0xIDAgTDIzIDAgTDEyIDI0IFoiIGZpbGw9InBhcmFtKGZpbGwpICMxQTFBMUEiLz48L3N2Zz4K" name="name" type="QString" />
                <Option value="0,0" name="offset" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="46,125,79,255" name="outline_color" type="QString" />
                <Option value="0" name="outline_width" type="QString" />
                <Option value="MM" name="outline_width_unit" type="QString" />
                <Option value="diameter" name="scale_method" type="QString" />
                <Option value="1.8" name="size" type="QString" />
                <Option value="MM" name="size_unit" type="QString" />
                <Option value="1" name="vertical_anchor_point" type="QString" />
              </Option>
              <data_defined_properties>
                <Option type="Map">
                  <Option value="" name="name" type="QString" />
                  <Option name="properties" type="Map">
                    <Option name="angle" type="Map">
                      <Option value="true" name="active" type="bool" />
                      <Option value="if(attribute(@feature, 'cote_inverse') = 1, 180, 0)" name="expression" type="QString" />
                      <Option value="3" name="type" type="int" />
                    </Option>
                  </Option>
                  <Option value="collection" name="type" type="QString" />
                </Option>
              </data_defined_properties>
            </layer>
          </symbol>
        </layer>
      </symbol>
      <symbol alpha="1" name="5" type="line" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10">
        <layer class="SimpleLine" enabled="1" pass="0" locked="0">
          <Option type="Map">
            <Option value="158,158,158,255" name="line_color" type="QString" />
            <Option value="0.3" name="line_width" type="QString" />
            <Option value="MM" name="line_width_unit" type="QString" />
            <Option value="dash" name="line_style" type="QString" />
          </Option>
        </layer>
      </symbol>
    </symbols>
    <rotation />
    <sizescale />
  </renderer-v2>
  <layerGeometryType>1</layerGeometryType>
</qgis>
